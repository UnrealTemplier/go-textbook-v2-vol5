package step05

import (
	"sync"
	"sync/atomic"
	"testing"
	"unsafe"
)

func TestCacheLineLayout(t *testing.T) {
	if sz := unsafe.Sizeof(CounterPadded{}); sz < 64 {
		t.Fatalf("expected CounterPadded >= 64 bytes, got %d", sz)
	}

	st := NewStore()
	st.Set("alpha", []byte("123"))
	if v, ok := st.Get("alpha"); !ok || string(v) != "123" {
		t.Fatalf("Get(alpha) failed: ok=%v v=%q", ok, v)
	}
	_, _ = st.Get("missing")
	hits, misses := st.Stats()
	if hits != 1 || misses != 1 {
		t.Fatalf("unexpected stats: hits=%d misses=%d", hits, misses)
	}
}

// Честный бенчмарк False Sharing: каждый из P воркеров пишет СТРОГО в свой собственный индекс [id],
// но в CounterUnpadded соседние индексы лежат в одной 64-байтной кэш-линии!
func BenchmarkCountersUnpadded(b *testing.B) {
	var counters [64]CounterUnpadded
	var nextID atomic.Int64

	b.RunParallel(func(pb *testing.PB) {
		id := int(nextID.Add(1)-1) & 63
		for pb.Next() {
			counters[id].Value.Add(1)
		}
	})
}

func BenchmarkCountersPadded(b *testing.B) {
	var counters [64]CounterPadded
	var nextID atomic.Int64

	b.RunParallel(func(pb *testing.PB) {
		id := int(nextID.Add(1)-1) & 63
		for pb.Next() {
			counters[id].Value.Add(1)
		}
	})
}

func TestStoreParallelAccess(t *testing.T) {
	st := NewStore()
	var wg sync.WaitGroup
	for g := range 8 {
		wg.Go(func() {
			k := string(rune('a' + g))
			for range 100 {
				st.Set(k, []byte("ok"))
				_, _ = st.Get(k)
			}
		})
	}
	wg.Wait()
}
