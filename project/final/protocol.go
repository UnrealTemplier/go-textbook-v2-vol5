package final

import (
	"encoding/binary"
	"errors"
	"io"
)

const (
	MagicByte byte = 0x54 // 'T' — TurboCache Binary Protocol

	OpSet byte = 1
	OpGet byte = 2
	OpDel byte = 3

	StatusOK       byte = 0
	StatusNotFound byte = 1
	StatusErr      byte = 2

	ReqHeaderSize  = 12
	RespHeaderSize = 5
	MaxFrameBytes  = 4 * 1024 * 1024
)

var (
	ErrBadMagic      = errors.New("tcbp: invalid magic byte")
	ErrFrameTooLarge = errors.New("tcbp: frame exceeds max size")
)

// AppendRequest кодирует бинарный запрос TCBP в dst.
func AppendRequest(dst []byte, op byte, key, val []byte, ttlSec uint32) []byte {
	need := ReqHeaderSize + len(key) + len(val)
	if cap(dst)-len(dst) < need {
		grown := make([]byte, len(dst), len(dst)+need+256)
		copy(grown, dst)
		dst = grown
	}
	start := len(dst)
	dst = dst[:start+need]
	b := dst[start:]

	b[0] = MagicByte
	b[1] = op
	binary.BigEndian.PutUint16(b[2:4], uint16(len(key)))
	binary.BigEndian.PutUint32(b[4:8], uint32(len(val)))
	binary.BigEndian.PutUint32(b[8:12], ttlSec)
	copy(b[ReqHeaderSize:], key)
	copy(b[ReqHeaderSize+len(key):], val)
	return dst
}

// ReadRequestHeader читает 12-байтный заголовок TCBP.
func ReadRequestHeader(r io.Reader, hdr *[ReqHeaderSize]byte) (op byte, kLen, vLen int, ttlSec uint32, err error) {
	if _, err = io.ReadFull(r, hdr[:]); err != nil {
		return 0, 0, 0, 0, err
	}
	if hdr[0] != MagicByte {
		return 0, 0, 0, 0, ErrBadMagic
	}
	kLen = int(binary.BigEndian.Uint16(hdr[2:4]))
	vLen = int(binary.BigEndian.Uint32(hdr[4:8]))
	ttlSec = binary.BigEndian.Uint32(hdr[8:12])
	if kLen+vLen > MaxFrameBytes {
		return 0, 0, 0, 0, ErrFrameTooLarge
	}
	return hdr[1], kLen, vLen, ttlSec, nil
}

// AppendResponseHeader записывает 5-байтный заголовок ответа TCBP (payload пишется следом).
func AppendResponseHeader(dst []byte, status byte, valLen int) []byte {
	var hdr [RespHeaderSize]byte
	hdr[0] = status
	binary.BigEndian.PutUint32(hdr[1:5], uint32(valLen))
	return append(dst, hdr[:]...)
}

// ReadResponse читает один бинарный ответ TCBP в scratch без аллокаций.
func ReadResponse(r io.Reader, hdr *[RespHeaderSize]byte, scratch []byte) (status byte, val []byte, nextScratch []byte, err error) {
	if _, err = io.ReadFull(r, hdr[:]); err != nil {
		return 0, nil, scratch, err
	}
	vLen := int(binary.BigEndian.Uint32(hdr[1:5]))
	if vLen > MaxFrameBytes {
		return 0, nil, scratch, ErrFrameTooLarge
	}
	if vLen == 0 {
		return hdr[0], nil, scratch, nil
	}
	if cap(scratch) < vLen {
		scratch = make([]byte, vLen)
	}
	out := scratch[:vLen]
	if _, err = io.ReadFull(r, out); err != nil {
		return 0, nil, scratch, err
	}
	return hdr[0], out, scratch, nil
}
