package final

import (
	"bytes"
	"fmt"
	"sync/atomic"
	"testing"

	"github.com/UnrealTemplier/go-textbook-v2-vol5/project/step01"
)

func buildKeyRing(n int) [][]byte {
	keys := make([][]byte, n)
	for i := range keys {
		keys[i] = fmt.Appendf(nil, "session:user:%04d", i)
	}
	return keys
}

func buildStringKeyRing(n int) []string {
	keys := make([]string, n)
	for i := range keys {
		keys[i] = fmt.Sprintf("session:user:%04d", i)
	}
	return keys
}

// BenchmarkStoreStep01_Parallel сравнивает наивный глобальный Mutex из step01
// под параллельной нагрузкой SET+GET.
func BenchmarkStoreStep01_Parallel(b *testing.B) {
	srv := step01.NewServer()
	defer srv.Close()

	keys := buildStringKeyRing(1024)
	val := bytes.Repeat([]byte("v"), 64)
	for _, k := range keys {
		srv.Set(k, val)
	}

	var seq atomic.Uint64
	b.ReportAllocs()
	b.ResetTimer()
	b.RunParallel(func(pb *testing.PB) {
		idx := int(seq.Add(1))
		for pb.Next() {
			idx++
			k := keys[idx&1023]
			if idx&7 == 0 {
				srv.Set(k, val)
			} else {
				_, _ = srv.Get(k)
			}
		}
	})
}

// BenchmarkStoreFinal_Parallel измеряет шардированное хранилище final
// с cache-line padding, zero-alloc lookup и переиспользованием буферов.
func BenchmarkStoreFinal_Parallel(b *testing.B) {
	st := NewStore(0)
	defer st.Close()

	keys := buildKeyRing(1024)
	val := bytes.Repeat([]byte("v"), 64)
	for _, k := range keys {
		st.Set(k, val, 0)
	}

	var seq atomic.Uint64
	b.ReportAllocs()
	b.ResetTimer()
	b.RunParallel(func(pb *testing.PB) {
		idx := int(seq.Add(1))
		dst := make([]byte, 0, 128)
		for pb.Next() {
			idx++
			k := keys[idx&1023]
			if idx&7 == 0 {
				st.Set(k, val, 0)
			} else {
				dst, _ = st.GetAppend(k, dst[:0])
			}
		}
	})
}

// BenchmarkTCPStep01_Loopback измеряет сквозной запрос SET+GET поверх TCP loopback
// через построчный JSON-протокол step01.
func BenchmarkTCPStep01_Loopback(b *testing.B) {
	srv := step01.NewServer()
	addr, err := srv.ListenAndServe("127.0.0.1:0")
	if err != nil {
		b.Fatal(err)
	}
	defer srv.Close()

	cl, err := step01.Dial(addr)
	if err != nil {
		b.Fatal(err)
	}
	defer cl.Close()

	keys := buildStringKeyRing(256)
	val := bytes.Repeat([]byte("x"), 64)
	for _, k := range keys {
		if _, err := cl.Do(step01.Request{Op: "SET", Key: k, Value: val}); err != nil {
			b.Fatal(err)
		}
	}

	b.ReportAllocs()
	i := 0
	for b.Loop() {
		k := keys[i&255]
		i++
		if _, err := cl.Do(step01.Request{Op: "GET", Key: k}); err != nil {
			b.Fatal(err)
		}
	}
}

// BenchmarkTCPFinal_Loopback измеряет одиночный запрос GET поверх TCP loopback
// с бинарным протоколом TCBP (без батчинга).
func BenchmarkTCPFinal_Loopback(b *testing.B) {
	srv := NewServer(ServerConfig{FlushEvery: 1})
	addr, err := srv.ListenAndServe("127.0.0.1:0")
	if err != nil {
		b.Fatal(err)
	}
	defer srv.Close()

	cl, err := Dial(addr)
	if err != nil {
		b.Fatal(err)
	}
	defer cl.Close()

	keys := buildKeyRing(256)
	val := bytes.Repeat([]byte("x"), 64)
	for _, k := range keys {
		if err := cl.Set(k, val, 0); err != nil {
			b.Fatal(err)
		}
	}

	b.ReportAllocs()
	i := 0
	for b.Loop() {
		k := keys[i&255]
		i++
		if _, ok, err := cl.Get(k); err != nil || !ok {
			b.Fatalf("Get failed: ok=%v err=%v", ok, err)
		}
	}
}

// BenchmarkTCPFinal_Pipelined измеряет пропускную способность TCBP с конвейеризацией
// пачек по 16 операций GET за один round-trip (целевой режим TurboCache).
func BenchmarkTCPFinal_Pipelined(b *testing.B) {
	srv := NewServer(ServerConfig{FlushEvery: 16})
	addr, err := srv.ListenAndServe("127.0.0.1:0")
	if err != nil {
		b.Fatal(err)
	}
	defer srv.Close()

	cl, err := Dial(addr)
	if err != nil {
		b.Fatal(err)
	}
	defer cl.Close()

	keys := buildKeyRing(256)
	val := bytes.Repeat([]byte("x"), 64)
	for _, k := range keys {
		if err := cl.Set(k, val, 0); err != nil {
			b.Fatal(err)
		}
	}

	const batchSize = 16
	b.ReportAllocs()
	i := 0
	for b.Loop() {
		for range batchSize {
			k := keys[i&255]
			i++
			if err := cl.QueueGet(k); err != nil {
				b.Fatal(err)
			}
		}
		if err := cl.FlushAndReadBatch(batchSize); err != nil {
			b.Fatal(err)
		}
	}
	b.ReportMetric(float64(batchSize), "ops/iter")
}
