package step06

import (
	"bufio"
	"context"
	"net"
	"sync"
	"syscall"
)

// ListenConfigWithReuse возвращает net.ListenConfig с настройкой сокетных опций Linux
// на уровне сырого файлового дескриптора через Control.
func ListenConfigWithReuse() net.ListenConfig {
	return net.ListenConfig{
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
}

// Listen запускает TCP-слушатель с настроенными опциями ядра.
func Listen(ctx context.Context, addr string) (net.Listener, error) {
	lc := ListenConfigWithReuse()
	return lc.Listen(ctx, "tcp", addr)
}

// WriteBatch отправляет набор фрагментов за один системный вызов writev через net.Buffers.
func WriteBatch(conn net.Conn, chunks ...[]byte) (int64, error) {
	bufs := net.Buffers(chunks)
	return bufs.WriteTo(conn)
}

// BufioPool переиспользует bufio.Reader и bufio.Writer через Reset(),
// не выделяя 4 КБ буферы заново на каждом новом TCP-соединении.
type BufioPool struct {
	readers sync.Pool
	writers sync.Pool
}

// NewBufioPool создаёт пул буферизированных читателей и писателей с заданным размером буфера.
func NewBufioPool(bufSize int) *BufioPool {
	return &BufioPool{
		readers: sync.Pool{
			New: func() any {
				return bufio.NewReaderSize(nil, bufSize)
			},
		},
		writers: sync.Pool{
			New: func() any {
				return bufio.NewWriterSize(nil, bufSize)
			},
		},
	}
}

// GetReader возвращает bufio.Reader, привязанный к conn.
func (p *BufioPool) GetReader(conn net.Conn) *bufio.Reader {
	r := p.readers.Get().(*bufio.Reader)
	r.Reset(conn)
	return r
}

// PutReader отвязывает bufio.Reader от соединения и возвращает в пул.
func (p *BufioPool) PutReader(r *bufio.Reader) {
	r.Reset(nil)
	p.readers.Put(r)
}

// GetWriter возвращает bufio.Writer, привязанный к conn.
func (p *BufioPool) GetWriter(conn net.Conn) *bufio.Writer {
	w := p.writers.Get().(*bufio.Writer)
	w.Reset(conn)
	return w
}

// PutWriter отвязывает bufio.Writer от соединения и возвращает в пул.
func (p *BufioPool) PutWriter(w *bufio.Writer) {
	w.Reset(nil)
	p.writers.Put(w)
}
