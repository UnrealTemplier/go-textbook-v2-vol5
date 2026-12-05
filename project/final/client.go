package final

import (
	"bufio"
	"net"
)

// Client реализует zero-alloc TCBP-клиент с поддержкой пакетной конвейеризации.
type Client struct {
	conn    net.Conn
	br      *bufio.Reader
	bw      *bufio.Writer
	hdr     [RespHeaderSize]byte
	reqBuf  []byte
	scratch []byte
}

// Dial подключается к финальному TCP-серверу TurboCache.
func Dial(addr string) (*Client, error) {
	conn, err := net.Dial("tcp", addr)
	if err != nil {
		return nil, err
	}
	if tc, ok := conn.(*net.TCPConn); ok {
		_ = tc.SetNoDelay(true)
	}
	return &Client{
		conn:    conn,
		br:      bufio.NewReaderSize(conn, ioBufSize),
		bw:      bufio.NewWriterSize(conn, ioBufSize),
		reqBuf:  make([]byte, 0, 4096),
		scratch: make([]byte, 0, 4096),
	}, nil
}

// Close закрывает TCP-соединение.
func (c *Client) Close() error {
	return c.conn.Close()
}

// Set отправляет один запрос OpSet.
func (c *Client) Set(key, val []byte, ttlSec uint32) error {
	c.reqBuf = AppendRequest(c.reqBuf[:0], OpSet, key, val, ttlSec)
	if _, err := c.bw.Write(c.reqBuf); err != nil {
		return err
	}
	if err := c.bw.Flush(); err != nil {
		return err
	}
	status, _, next, err := ReadResponse(c.br, &c.hdr, c.scratch)
	c.scratch = next
	if err != nil {
		return err
	}
	if status != StatusOK {
		return ErrBadMagic
	}
	return nil
}

// Get отправляет один запрос OpGet и возвращает срез внутри внутреннего scratch-буфера.
func (c *Client) Get(key []byte) ([]byte, bool, error) {
	c.reqBuf = AppendRequest(c.reqBuf[:0], OpGet, key, nil, 0)
	if _, err := c.bw.Write(c.reqBuf); err != nil {
		return nil, false, err
	}
	if err := c.bw.Flush(); err != nil {
		return nil, false, err
	}
	status, val, next, err := ReadResponse(c.br, &c.hdr, c.scratch)
	c.scratch = next
	if err != nil {
		return nil, false, err
	}
	return val, status == StatusOK, nil
}

// Del отправляет запрос OpDel.
func (c *Client) Del(key []byte) (bool, error) {
	c.reqBuf = AppendRequest(c.reqBuf[:0], OpDel, key, nil, 0)
	if _, err := c.bw.Write(c.reqBuf); err != nil {
		return false, err
	}
	if err := c.bw.Flush(); err != nil {
		return false, err
	}
	status, _, next, err := ReadResponse(c.br, &c.hdr, c.scratch)
	c.scratch = next
	if err != nil {
		return false, err
	}
	return status == StatusOK, nil
}

// QueueSet добавляет OpSet в исходящий буфер без немедленного Flush (pipelining).
func (c *Client) QueueSet(key, val []byte, ttlSec uint32) error {
	c.reqBuf = AppendRequest(c.reqBuf[:0], OpSet, key, val, ttlSec)
	_, err := c.bw.Write(c.reqBuf)
	return err
}

// QueueGet добавляет OpGet в исходящий буфер без немедленного Flush (pipelining).
func (c *Client) QueueGet(key []byte) error {
	c.reqBuf = AppendRequest(c.reqBuf[:0], OpGet, key, nil, 0)
	_, err := c.bw.Write(c.reqBuf)
	return err
}

// FlushAndReadBatch сбрасывает накопившиеся в буфере запросы и вычитывает count ответов.
func (c *Client) FlushAndReadBatch(count int) error {
	if err := c.bw.Flush(); err != nil {
		return err
	}
	for range count {
		_, _, next, err := ReadResponse(c.br, &c.hdr, c.scratch)
		c.scratch = next
		if err != nil {
			return err
		}
	}
	return nil
}
