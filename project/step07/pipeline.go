package step07

import (
	"bufio"
	"encoding/binary"
	"errors"
	"io"
	"net"
	"time"
)

const (
	MagicByte    byte = 0x54
	OpSet        byte = 1
	OpGet        byte = 2
	OpDel        byte = 3
	StatusOK     byte = 0
	StatusMiss   byte = 1
	StatusErr    byte = 2
	HeaderSize        = 12
	RespHdrSize       = 5
	MaxFrameSize      = 1024 * 1024
)

var (
	ErrBadMagic      = errors.New("pipeline: bad magic")
	ErrFrameTooLarge = errors.New("pipeline: frame too large")
)

// Handler обрабатывает декодированный кадр без выделения памяти под ключ и ответ.
type Handler interface {
	Handle(op byte, key, val []byte, ttlSec uint32, out []byte) []byte
}

// ConnConfig задаёт жёсткие дедлайны и порог сброса батча для защиты от Slowloris.
type ConnConfig struct {
	ReadTimeout  time.Duration
	WriteTimeout time.Duration
	FlushEvery   int
}

// ServePipelined читает все готовые кадры из буфера tcp-соединения, накапливает ответы
// и делает Flush один раз на всю пачку (или при отсутствии готовых байтов в буфере).
func ServePipelined(conn net.Conn, h Handler, cfg ConnConfig) error {
	br := bufio.NewReaderSize(conn, 32*1024)
	bw := bufio.NewWriterSize(conn, 32*1024)
	scratch := make([]byte, 0, 4096)
	outBuf := make([]byte, 0, 4096)
	pending := 0

	for {
		if cfg.ReadTimeout > 0 {
			_ = conn.SetReadDeadline(time.Now().Add(cfg.ReadTimeout))
		}
		var hdr [HeaderSize]byte
		if _, err := io.ReadFull(br, hdr[:]); err != nil {
			if errors.Is(err, io.EOF) {
				if pending > 0 {
					_ = bw.Flush()
				}
				return nil
			}
			return err
		}
		if hdr[0] != MagicByte {
			return ErrBadMagic
		}
		kLen := int(binary.BigEndian.Uint16(hdr[2:4]))
		vLen := int(binary.BigEndian.Uint32(hdr[4:8]))
		ttl := binary.BigEndian.Uint32(hdr[8:12])
		bodyLen := kLen + vLen
		if bodyLen > MaxFrameSize {
			return ErrFrameTooLarge
		}
		if cap(scratch) < bodyLen {
			scratch = make([]byte, bodyLen)
		}
		body := scratch[:bodyLen]
		if bodyLen > 0 {
			if _, err := io.ReadFull(br, body); err != nil {
				return err
			}
		}

		outBuf = h.Handle(hdr[1], body[:kLen], body[kLen:], ttl, outBuf[:0])
		if _, err := bw.Write(outBuf); err != nil {
			return err
		}
		pending++

		// Ключевой приём конвейера: пока в буфере чтения остались готовые кадры
		// (br.Buffered() > 0) и пачка не превысила лимит, не тратим syscall на Flush.
		if br.Buffered() == 0 || (cfg.FlushEvery > 0 && pending >= cfg.FlushEvery) {
			if cfg.WriteTimeout > 0 {
				_ = conn.SetWriteDeadline(time.Now().Add(cfg.WriteTimeout))
			}
			if err := bw.Flush(); err != nil {
				return err
			}
			pending = 0
		}
	}
}
