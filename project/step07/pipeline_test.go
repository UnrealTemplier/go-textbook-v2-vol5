package step07

import (
	"bytes"
	"encoding/binary"
	"io"
	"net"
	"sync"
	"testing"
	"time"
)

type memHandler struct {
	mu   sync.Mutex
	data map[string][]byte
}

func (m *memHandler) Handle(op byte, key, val []byte, _ uint32, out []byte) []byte {
	m.mu.Lock()
	defer m.mu.Unlock()
	switch op {
	case OpSet:
		cp := make([]byte, len(val))
		copy(cp, val)
		m.data[string(key)] = cp
		return appendResp(out, StatusOK, nil)
	case OpGet:
		v, ok := m.data[string(key)]
		if !ok {
			return appendResp(out, StatusMiss, nil)
		}
		return appendResp(out, StatusOK, v)
	default:
		return appendResp(out, StatusErr, nil)
	}
}

func appendReq(dst []byte, op byte, key, val []byte) []byte {
	var hdr [HeaderSize]byte
	hdr[0] = MagicByte
	hdr[1] = op
	binary.BigEndian.PutUint16(hdr[2:4], uint16(len(key)))
	binary.BigEndian.PutUint32(hdr[4:8], uint32(len(val)))
	dst = append(dst, hdr[:]...)
	dst = append(dst, key...)
	return append(dst, val...)
}

func appendResp(dst []byte, status byte, val []byte) []byte {
	var hdr [RespHdrSize]byte
	hdr[0] = status
	binary.BigEndian.PutUint32(hdr[1:5], uint32(len(val)))
	dst = append(dst, hdr[:]...)
	return append(dst, val...)
}

func TestPipelinedBatchAndDeadline(t *testing.T) {
	srvConn, cliConn := net.Pipe()
	h := &memHandler{data: make(map[string][]byte)}

	errCh := make(chan error, 1)
	go func() {
		errCh <- ServePipelined(srvConn, h, ConnConfig{
			ReadTimeout:  time.Second,
			WriteTimeout: time.Second,
			FlushEvery:   16,
		})
	}()

	var batch []byte
	batch = appendReq(batch, OpSet, []byte("k1"), []byte("v1"))
	batch = appendReq(batch, OpSet, []byte("k2"), []byte("v2"))
	batch = appendReq(batch, OpGet, []byte("k1"), nil)
	batch = appendReq(batch, OpGet, []byte("k3"), nil)

	go func() {
		_, _ = cliConn.Write(batch)
	}()

	var resp [64]byte
	// Ожидаем 4 ответа: OK(), OK(), OK("v1"), Miss().
	wantLen := RespHdrSize*4 + 2
	if _, err := io.ReadFull(cliConn, resp[:wantLen]); err != nil {
		t.Fatalf("ReadFull: %v", err)
	}
	if resp[0] != StatusOK || resp[RespHdrSize] != StatusOK {
		t.Fatalf("unexpected first two statuses: %v", resp[:10])
	}
	off := RespHdrSize * 2
	if resp[off] != StatusOK || !bytes.Equal(resp[off+RespHdrSize:off+RespHdrSize+2], []byte("v1")) {
		t.Fatalf("unexpected GET k1 response")
	}
	off += RespHdrSize + 2
	if resp[off] != StatusMiss {
		t.Fatalf("expected StatusMiss for k3, got %d", resp[off])
	}

	_ = cliConn.Close()
	if err := <-errCh; err != nil {
		t.Fatalf("ServePipelined error: %v", err)
	}
}
