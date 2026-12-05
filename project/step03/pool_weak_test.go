package step03

import (
	"bytes"
	"runtime"
	"testing"
	"time"
)

func TestBufferPoolCapGuard(t *testing.T) {
	pool := NewBufferPool(256)

	small := pool.Acquire()
	*small = append(*small, "hello"...)
	pool.Release(small)

	reused := pool.Acquire()
	if len(*reused) != 0 || cap(*reused) < 256 {
		t.Fatalf("unexpected buffer state: len=%d cap=%d", len(*reused), cap(*reused))
	}
	pool.Release(reused)

	huge := make([]byte, maxPoolCap+1024)
	pool.Release(&huge) // Не должен попасть в пул.
}

func TestArenaBlobAndWeakCleanup(t *testing.T) {
	idx := NewWeakIndex(4096)
	slot := idx.PutBlob([]byte("zero-gc-payload"))

	buf := make([]byte, 0, 64)
	out, ok := idx.ReadBlob(slot, buf)
	if !ok || !bytes.Equal(out, []byte("zero-gc-payload")) {
		t.Fatalf("ReadBlob failed: ok=%v out=%q", ok, out)
	}

	func() {
		d := idx.RegisterDescriptor(77)
		if got := idx.LookupDescriptor(77); got != d {
			t.Fatalf("expected live descriptor")
		}
	}()

	// Провоцируем GC и даём фоновой горутине cleanup выполниться.
	for range 10 {
		runtime.GC()
		if idx.CleanedCount() >= 1 && idx.LookupDescriptor(77) == nil {
			return
		}
		time.Sleep(5 * time.Millisecond)
	}
	t.Fatalf("expected weak descriptor cleanup, cleaned=%d", idx.CleanedCount())
}
