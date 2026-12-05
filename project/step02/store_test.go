package step02

import (
	"bytes"
	"fmt"
	"sync"
	"testing"
	"testing/synctest"
	"time"
)

func TestStoreTTLSynctest(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		st := NewStore(500 * time.Millisecond)
		defer st.Close()

		st.Set("session:1", []byte("token-abc"), 1200*time.Millisecond)
		st.Set("persist:1", []byte("keep"), 0)

		if got, ok := st.Get("session:1"); !ok || !bytes.Equal(got, []byte("token-abc")) {
			t.Fatalf("expected active key, got ok=%v val=%q", ok, got)
		}

		// Продвигаем виртуальные часы пузыря synctest:
		// фоновый тикер сработает детерминированно без реального ожидания на стене.
		time.Sleep(1500 * time.Millisecond)
		synctest.Wait()

		if _, ok := st.Get("session:1"); ok {
			t.Fatal("expected session:1 to expire after 1.5s")
		}
		if got, ok := st.Get("persist:1"); !ok || !bytes.Equal(got, []byte("keep")) {
			t.Fatalf("expected persist:1 to stay alive, got ok=%v", ok)
		}
		if n := st.Len(); n != 1 {
			t.Fatalf("expected 1 remaining key after sweep, got %d", n)
		}
	})
}

func TestStoreShardedParallel(t *testing.T) {
	st := NewStore(0)
	defer st.Close()

	var wg sync.WaitGroup
	for g := range 16 {
		wg.Go(func() {
			for i := range 200 {
				k := fmt.Sprintf("shard-%d-%d", g, i)
				v := []byte("value-data")
				st.Set(k, v, time.Minute)
				got, ok := st.Get(k)
				if !ok || !bytes.Equal(got, v) {
					t.Errorf("key %s mismatch", k)
					return
				}
			}
		})
	}
	wg.Wait()
}
