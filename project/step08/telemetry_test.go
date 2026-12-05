package step08

import (
	"testing"
	"time"
)

func TestRuntimeSnapshotAndFlightRecorder(t *testing.T) {
	snap := ReadSnapshot()
	if snap.Goroutines <= 0 || snap.TotalHeapBytes == 0 {
		t.Fatalf("unexpected snapshot: %+v", snap)
	}

	rec, err := NewLatencyRecorder(10*time.Millisecond, 512*1024)
	if err != nil {
		t.Fatalf("NewLatencyRecorder: %v", err)
	}
	defer rec.Close()

	// Штатная быстрая операция не должна сбрасывать трассу.
	if rec.Observe(200 * time.Microsecond) {
		t.Fatal("fast op must not trigger trace capture")
	}

	// Аномалия задержки срабатывает и пишет непустой бинарный поток trace v2.
	if !rec.Observe(25 * time.Millisecond) {
		t.Fatal("expected trace capture on slow op")
	}
	if len(rec.TraceBytes()) == 0 {
		t.Fatal("expected non-empty flight recorder trace bytes")
	}
}
