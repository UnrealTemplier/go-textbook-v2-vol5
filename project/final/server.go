package final

import (
	"bufio"
	"context"
	"encoding/binary"
	"errors"
	"io"
	"net"
	"runtime/trace"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

const (
	ioBufSize  = 32 * 1024
	maxPoolCap = 128 * 1024
)

// ServerConfig настраивает таймауты, пайплайнинг и порог FlightRecorder.
type ServerConfig struct {
	SweepInterval   time.Duration
	ReadTimeout     time.Duration
	WriteTimeout    time.Duration
	FlushEvery      int
	SlowThreshold   time.Duration
	FlightMaxBytes  uint64
	EnableTelemetry bool
}

// Server объединяет все оптимизации TurboCache: 64 шарда с cache-line padding,
// бинарный протокол TCBP, zero-alloc lookup, пулы bufio/scratch, pipelining и FlightRecorder.
type Server struct {
	store *Store
	cfg   ServerConfig

	ln   net.Listener
	wg   sync.WaitGroup
	quit chan struct{}

	readerPool  sync.Pool
	writerPool  sync.Pool
	scratchPool sync.Pool

	fr          *trace.FlightRecorder
	traceSaved  atomic.Bool
	traceBytes  []byte
	traceMu     sync.Mutex
	slowCount   atomic.Uint64
}

// NewServer создаёт финальный оптимизированный сервер TurboCache.
func NewServer(cfg ServerConfig) *Server {
	if cfg.FlushEvery <= 0 {
		cfg.FlushEvery = 32
	}
	s := &Server{
		store: NewStore(cfg.SweepInterval),
		cfg:   cfg,
		quit:  make(chan struct{}),
		readerPool: sync.Pool{
			New: func() any { return bufio.NewReaderSize(nil, ioBufSize) },
		},
		writerPool: sync.Pool{
			New: func() any { return bufio.NewWriterSize(nil, ioBufSize) },
		},
		scratchPool: sync.Pool{
			New: func() any {
				b := make([]byte, 0, 4096)
				return &b
			},
		},
	}
	if cfg.EnableTelemetry {
		maxB := cfg.FlightMaxBytes
		if maxB == 0 {
			maxB = 512 * 1024
		}
		fr := trace.NewFlightRecorder(trace.FlightRecorderConfig{
			MinAge:   2 * time.Second,
			MaxBytes: maxB,
		})
		if err := fr.Start(); err == nil {
			s.fr = fr
		}
	}
	return s
}

// Store возвращает нижележащее хранилище.
func (s *Server) Store() *Store {
	return s.store
}

// ListenAndServe запускает TCP-сервер с сокетными опциями Linux и пулами буферов.
func (s *Server) ListenAndServe(addr string) (string, error) {
	lc := net.ListenConfig{
		Control: func(network, address string, c syscall.RawConn) error {
			var sockErr error
			if err := c.Control(func(fd uintptr) {
				sockErr = configureListenSocket(fd)
			}); err != nil {
				return err
			}
			return sockErr
		},
	}
	ln, err := lc.Listen(context.Background(), "tcp", addr)
	if err != nil {
		return "", err
	}
	s.ln = ln

	s.wg.Go(func() {
		for {
			conn, err := ln.Accept()
			if err != nil {
				select {
				case <-s.quit:
					return
				default:
					return
				}
			}
			if tc, ok := conn.(*net.TCPConn); ok {
				_ = tc.SetNoDelay(true)
			}
			s.wg.Go(func() {
				s.handleConn(conn)
			})
		}
	})

	return ln.Addr().String(), nil
}

// Close останавливает сервер, FlightRecorder и фоновую очистку TTL.
func (s *Server) Close() error {
	select {
	case <-s.quit:
	default:
		close(s.quit)
	}
	var err error
	if s.ln != nil {
		err = s.ln.Close()
	}
	s.wg.Wait()
	s.store.Close()
	if s.fr != nil {
		s.fr.Stop()
	}
	return err
}

func (s *Server) acquireScratch() *[]byte {
	bp := s.scratchPool.Get().(*[]byte)
	*bp = (*bp)[:0]
	return bp
}

func (s *Server) releaseScratch(bp *[]byte) {
	if bp == nil || cap(*bp) > maxPoolCap {
		return
	}
	*bp = (*bp)[:0]
	s.scratchPool.Put(bp)
}

func (s *Server) handleConn(conn net.Conn) {
	defer conn.Close()

	br := s.readerPool.Get().(*bufio.Reader)
	br.Reset(conn)
	defer func() {
		br.Reset(nil)
		s.readerPool.Put(br)
	}()

	bw := s.writerPool.Get().(*bufio.Writer)
	bw.Reset(conn)
	defer func() {
		bw.Reset(nil)
		s.writerPool.Put(bw)
	}()

	reqPtr := s.acquireScratch()
	defer s.releaseScratch(reqPtr)
	respPtr := s.acquireScratch()
	defer s.releaseScratch(respPtr)

	reqBuf := *reqPtr
	respBuf := *respPtr
	pending := 0
	var hdr [ReqHeaderSize]byte

	for {
		if s.cfg.ReadTimeout > 0 {
			_ = conn.SetReadDeadline(time.Now().Add(s.cfg.ReadTimeout))
		}
		op, kLen, vLen, ttlSec, err := ReadRequestHeader(br, &hdr)
		if err != nil {
			if errors.Is(err, io.EOF) && pending > 0 {
				_ = bw.Flush()
			}
			*reqPtr = reqBuf
			*respPtr = respBuf
			return
		}
		bodyLen := kLen + vLen
		if cap(reqBuf) < bodyLen {
			reqBuf = make([]byte, bodyLen)
		}
		body := reqBuf[:bodyLen]
		if bodyLen > 0 {
			if _, err := io.ReadFull(br, body); err != nil {
				*reqPtr = reqBuf
				*respPtr = respBuf
				return
			}
		}

		var start time.Time
		if s.cfg.SlowThreshold > 0 {
			start = time.Now()
		}

		key := body[:kLen]
		val := body[kLen:]
		respBuf = s.dispatch(op, key, val, ttlSec, respBuf[:0])
		if _, err := bw.Write(respBuf); err != nil {
			*reqPtr = reqBuf
			*respPtr = respBuf
			return
		}
		pending++

		if s.cfg.SlowThreshold > 0 {
			if d := time.Since(start); d >= s.cfg.SlowThreshold {
				s.recordSlow(d)
			}
		}

		if br.Buffered() == 0 || pending >= s.cfg.FlushEvery {
			if s.cfg.WriteTimeout > 0 {
				_ = conn.SetWriteDeadline(time.Now().Add(s.cfg.WriteTimeout))
			}
			if err := bw.Flush(); err != nil {
				*reqPtr = reqBuf
				*respPtr = respBuf
				return
			}
			pending = 0
		}
	}
}

func (s *Server) dispatch(op byte, key, val []byte, ttlSec uint32, dst []byte) []byte {
	switch op {
	case OpSet:
		if len(key) == 0 {
			return AppendResponseHeader(dst, StatusErr, 0)
		}
		s.store.Set(key, val, time.Duration(ttlSec)*time.Second)
		return AppendResponseHeader(dst, StatusOK, 0)
	case OpGet:
		// Резервируем 5 байт под заголовок ответа, пишем значение сразу следом,
		// и затем заполняем точную длину — ноль лишних копирований!
		start := len(dst)
		dst = append(dst, 0, 0, 0, 0, 0)
		next, ok := s.store.GetAppend(key, dst)
		if !ok {
			next = dst[:start+RespHeaderSize]
			next[start] = StatusNotFound
			binary.BigEndian.PutUint32(next[start+1:start+RespHeaderSize], 0)
			return next
		}
		valLen := len(next) - (start + RespHeaderSize)
		next[start] = StatusOK
		binary.BigEndian.PutUint32(next[start+1:start+RespHeaderSize], uint32(valLen))
		return next
	case OpDel:
		if s.store.Delete(key) {
			return AppendResponseHeader(dst, StatusOK, 0)
		}
		return AppendResponseHeader(dst, StatusNotFound, 0)
	default:
		return AppendResponseHeader(dst, StatusErr, 0)
	}
}

func (s *Server) recordSlow(_ time.Duration) {
	s.slowCount.Add(1)
	if s.fr == nil || !s.fr.Enabled() {
		return
	}
	if !s.traceSaved.CompareAndSwap(false, true) {
		return
	}
	s.traceMu.Lock()
	defer s.traceMu.Unlock()
	var buf captureWriter
	if _, err := s.fr.WriteTo(&buf); err == nil {
		s.traceBytes = buf.data
	}
}

type captureWriter struct {
	data []byte
}

func (w *captureWriter) Write(p []byte) (int, error) {
	w.data = append(w.data, p...)
	return len(p), nil
}

// CapturedTrace возвращает снимок трассы FlightRecorder, если сработал порог SlowThreshold.
func (s *Server) CapturedTrace() []byte {
	s.traceMu.Lock()
	defer s.traceMu.Unlock()
	return s.traceBytes
}
