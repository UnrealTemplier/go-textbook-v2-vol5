package step04

import (
	"encoding/binary"
	"errors"
	"io"
	"unsafe"
)

const (
	MagicByte byte = 0x54 // 'T' — TurboCache Binary Protocol (TCBP)

	OpSet byte = 1
	OpGet byte = 2
	OpDel byte = 3

	StatusOK       byte = 0
	StatusNotFound byte = 1
	StatusErr      byte = 2

	// HeaderSize: magic(1) + op(1) + keyLen(2) + valLen(4) + ttlSec(4) = 12 байт.
	HeaderSize = 12
	// RespHeaderSize: status(1) + valLen(4) = 5 байт.
	RespHeaderSize = 5

	MaxFrameBytes = 4 * 1024 * 1024
)

var (
	ErrBadMagic      = errors.New("tcbp: invalid magic byte")
	ErrFrameTooLarge = errors.New("tcbp: frame exceeds limit")
)

// Frame представляет разобранный бинарный кадр запроса TCBP.
// Поля Key и Value ссылаются на слайс внутри переиспользуемого буфера чтения
// и действительны строго до следующего вызова чтения!
type Frame struct {
	Op     byte
	TTLSec uint32
	Key    []byte
	Value  []byte
}

// AppendRequest дописывает бинарный запрос TCBP в dst без лишних аллокаций.
func AppendRequest(dst []byte, op byte, key, val []byte, ttlSec uint32) []byte {
	need := HeaderSize + len(key) + len(val)
	if cap(dst)-len(dst) < need {
		grown := make([]byte, len(dst), len(dst)+need)
		copy(grown, dst)
		dst = grown
	}
	start := len(dst)
	dst = dst[:start+need]
	buf := dst[start:]

	buf[0] = MagicByte
	buf[1] = op
	binary.BigEndian.PutUint16(buf[2:4], uint16(len(key)))
	binary.BigEndian.PutUint32(buf[4:8], uint32(len(val)))
	binary.BigEndian.PutUint32(buf[8:12], ttlSec)
	copy(buf[HeaderSize:], key)
	copy(buf[HeaderSize+len(key):], val)
	return dst
}

// AppendResponse дописывает бинарный ответ TCBP в dst.
func AppendResponse(dst []byte, status byte, val []byte) []byte {
	need := RespHeaderSize + len(val)
	if cap(dst)-len(dst) < need {
		grown := make([]byte, len(dst), len(dst)+need)
		copy(grown, dst)
		dst = grown
	}
	start := len(dst)
	dst = dst[:start+need]
	buf := dst[start:]

	buf[0] = status
	binary.BigEndian.PutUint32(buf[1:5], uint32(len(val)))
	copy(buf[RespHeaderSize:], val)
	return dst
}

// ReadFrame читает один кадр TCBP из r в буфер scratch и возвращает Frame поверх scratch.
func ReadFrame(r io.Reader, scratch []byte) (Frame, []byte, error) {
	if cap(scratch) < HeaderSize {
		scratch = make([]byte, HeaderSize)
	}
	hdr := scratch[:HeaderSize]
	if _, err := io.ReadFull(r, hdr); err != nil {
		return Frame{}, scratch, err
	}
	if hdr[0] != MagicByte {
		return Frame{}, scratch, ErrBadMagic
	}
	op := hdr[1]
	kLen := int(binary.BigEndian.Uint16(hdr[2:4]))
	vLen := int(binary.BigEndian.Uint32(hdr[4:8]))
	ttl := binary.BigEndian.Uint32(hdr[8:12])

	bodyLen := kLen + vLen
	if bodyLen > MaxFrameBytes {
		return Frame{}, scratch, ErrFrameTooLarge
	}
	if cap(scratch) < bodyLen {
		scratch = make([]byte, bodyLen)
	}
	body := scratch[:bodyLen]
	if bodyLen > 0 {
		if _, err := io.ReadFull(r, body); err != nil {
			return Frame{}, scratch, err
		}
	}

	return Frame{
		Op:     op,
		TTLSec: ttl,
		Key:    body[:kLen],
		Value:  body[kLen:],
	}, scratch, nil
}

// UnsafeBytesToString создаёт временный string view поверх b без аллокации.
// КОНТРАКТ БЕЗОПАСНОСТИ: использовать только для чтения (например, map lookup)
// и никогда не сохранять полученную строку за пределами текущего вызова, пока b может измениться.
func UnsafeBytesToString(b []byte) string {
	if len(b) == 0 {
		return ""
	}
	return unsafe.String(unsafe.SliceData(b), len(b))
}
