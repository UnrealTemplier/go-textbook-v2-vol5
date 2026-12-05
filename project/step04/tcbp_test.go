package step04

import (
	"bytes"
	"testing"
)

func TestTCBPRoundTrip(t *testing.T) {
	var wire []byte
	wire = AppendRequest(wire, OpSet, []byte("session:99"), []byte("payload-xyz"), 60)
	wire = AppendRequest(wire, OpGet, []byte("session:99"), nil, 0)

	r := bytes.NewReader(wire)
	scratch := make([]byte, 0, 128)

	f1, scratch, err := ReadFrame(r, scratch)
	if err != nil {
		t.Fatalf("ReadFrame 1: %v", err)
	}
	if f1.Op != OpSet || f1.TTLSec != 60 || string(f1.Key) != "session:99" || string(f1.Value) != "payload-xyz" {
		t.Fatalf("unexpected frame 1: %+v", f1)
	}

	f2, _, err := ReadFrame(r, scratch)
	if err != nil {
		t.Fatalf("ReadFrame 2: %v", err)
	}
	if f2.Op != OpGet || UnsafeBytesToString(f2.Key) != "session:99" || len(f2.Value) != 0 {
		t.Fatalf("unexpected frame 2: %+v", f2)
	}
}

func BenchmarkAppendAndReadFrame(b *testing.B) {
	key := []byte("user:profile:10042")
	val := bytes.Repeat([]byte("a"), 64)
	wire := make([]byte, 0, 128)
	scratch := make([]byte, 128)
	var rd bytes.Reader

	b.ReportAllocs()
	for b.Loop() {
		wire = AppendRequest(wire[:0], OpSet, key, val, 30)
		rd.Reset(wire)
		f, nextScratch, err := ReadFrame(&rd, scratch)
		if err != nil || len(f.Value) != 64 {
			b.Fatalf("unexpected error: %v", err)
		}
		scratch = nextScratch
	}
}
