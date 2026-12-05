package step08

import (
	"bytes"
	"runtime/metrics"
	"runtime/pprof"
	"runtime/trace"
	"sync/atomic"
	"time"
)

// RuntimeSnapshot отражает актуальное состояние памяти и GC рантайма Go 1.27
// без Stop-The-World пауз, характерных для ReadMemStats.
type RuntimeSnapshot struct {
	HeapObjectsBytes uint64
	TotalHeapBytes   uint64
	GCCycles         uint64
	Goroutines       int
	LeakedGoroutines int
}

// ReadSnapshot снимает срез метрик через пакет runtime/metrics.
func ReadSnapshot() RuntimeSnapshot {
	samples := []metrics.Sample{
		{Name: "/memory/classes/heap/objects:bytes"},
		{Name: "/memory/classes/total:bytes"},
		{Name: "/gc/cycles/total:gc-cycles"},
	}
	metrics.Read(samples)

	var snap RuntimeSnapshot
	if samples[0].Value.Kind() == metrics.KindUint64 {
		snap.HeapObjectsBytes = samples[0].Value.Uint64()
	}
	if samples[1].Value.Kind() == metrics.KindUint64 {
		snap.TotalHeapBytes = samples[1].Value.Uint64()
	}
	if samples[2].Value.Kind() == metrics.KindUint64 {
		snap.GCCycles = samples[2].Value.Uint64()
	}
	if p := pprof.Lookup("goroutine"); p != nil {
		snap.Goroutines = p.Count()
	}
	if p := pprof.Lookup("goroutineleak"); p != nil {
		snap.LeakedGoroutines = p.Count()
	}
	return snap
}

// LatencyRecorder оборачивает runtime/trace.FlightRecorder и сохраняет снимок
// кольцевого буфера трассы при первом превышении порога задержки.
type LatencyRecorder struct {
	fr        *trace.FlightRecorder
	threshold time.Duration
	captured  atomic.Bool
	traceBuf  bytes.Buffer
}

// NewLatencyRecorder создаёт FlightRecorder с окном до maxBytes.
func NewLatencyRecorder(threshold time.Duration, maxBytes uint64) (*LatencyRecorder, error) {
	fr := trace.NewFlightRecorder(trace.FlightRecorderConfig{
		MinAge:   2 * time.Second,
		MaxBytes: maxBytes,
	})
	if err := fr.Start(); err != nil {
		return nil, err
	}
	return &LatencyRecorder{
		fr:        fr,
		threshold: threshold,
	}, nil
}

// Observe проверяет длительность операции и при аномалии сохраняет трассу инцидента.
func (lr *LatencyRecorder) Observe(d time.Duration) (dumped bool) {
	if d < lr.threshold || !lr.fr.Enabled() {
		return false
	}
	if !lr.captured.CompareAndSwap(false, true) {
		return false
	}
	_, err := lr.fr.WriteTo(&lr.traceBuf)
	return err == nil && lr.traceBuf.Len() > 0
}

// TraceBytes возвращает захваченную бинарную трассу (для разбора в go tool trace).
func (lr *LatencyRecorder) TraceBytes() []byte {
	return lr.traceBuf.Bytes()
}

// Close останавливает FlightRecorder.
func (lr *LatencyRecorder) Close() {
	lr.fr.Stop()
}
