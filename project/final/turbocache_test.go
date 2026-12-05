package final

import (
	"bytes"
	"fmt"
	"sync"
	"testing"
	"time"
)

func TestFinalServerCRUDAndParallel(t *testing.T) {
	srv := NewServer(ServerConfig{
		SweepInterval:   100 * time.Millisecond,
		ReadTimeout:     2 * time.Second,
		WriteTimeout:    2 * time.Second,
		FlushEvery:      16,
		EnableTelemetry: true,
	})
	addr, err := srv.ListenAndServe("127.0.0.1:0")
	if err != nil {
		t.Fatalf("ListenAndServe: %v", err)
	}
	defer srv.Close()

	cl, err := Dial(addr)
	if err != nil {
		t.Fatalf("Dial: %v", err)
	}
	defer cl.Close()

	if err := cl.Set([]byte("alpha"), []byte("payload-1"), 0); err != nil {
		t.Fatalf("Set: %v", err)
	}
	val, ok, err := cl.Get([]byte("alpha"))
	if err != nil || !ok || !bytes.Equal(val, []byte("payload-1")) {
		t.Fatalf("Get: ok=%v val=%q err=%v", ok, val, err)
	}

	deleted, err := cl.Del([]byte("alpha"))
	if err != nil || !deleted {
		t.Fatalf("Del: deleted=%v err=%v", deleted, err)
	}
	if _, ok, err := cl.Get([]byte("alpha")); err != nil || ok {
		t.Fatalf("expected miss after Del: ok=%v err=%v", ok, err)
	}

	// Параллельная нагрузка на разные шарды
	var wg sync.WaitGroup
	for g := range 8 {
		wg.Go(func() {
			c, err := Dial(addr)
			if err != nil {
				t.Errorf("Dial(%d): %v", g, err)
				return
			}
			defer c.Close()

			for i := range 50 {
				k := fmt.Appendf(nil, "key-%d-%d", g, i)
				v := fmt.Appendf(nil, "val-%d-%d", g, i)
				if err := c.Set(k, v, 0); err != nil {
					t.Errorf("Set: %v", err)
					return
				}
				got, ok, err := c.Get(k)
				if err != nil || !ok || !bytes.Equal(got, v) {
					t.Errorf("Get(%s): ok=%v got=%q err=%v", k, ok, got, err)
					return
				}
			}
		})
	}
	wg.Wait()
}
