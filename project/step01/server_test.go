package step01

import (
	"bytes"
	"fmt"
	"sync"
	"testing"
)

func TestServerBasicCRUD(t *testing.T) {
	srv := NewServer()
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

	resp, err := cl.Do(Request{Op: "SET", Key: "user:42", Value: []byte("alice")})
	if err != nil || !resp.OK {
		t.Fatalf("SET failed: resp=%+v err=%v", resp, err)
	}

	resp, err = cl.Do(Request{Op: "GET", Key: "user:42"})
	if err != nil || !resp.OK || !resp.Found || !bytes.Equal(resp.Value, []byte("alice")) {
		t.Fatalf("GET failed: resp=%+v err=%v", resp, err)
	}

	resp, err = cl.Do(Request{Op: "DEL", Key: "user:42"})
	if err != nil || !resp.OK || !resp.Found {
		t.Fatalf("DEL failed: resp=%+v err=%v", resp, err)
	}

	resp, err = cl.Do(Request{Op: "GET", Key: "user:42"})
	if err != nil || !resp.OK || resp.Found {
		t.Fatalf("GET after DEL expected miss: resp=%+v err=%v", resp, err)
	}
}

func TestServerConcurrent(t *testing.T) {
	srv := NewServer()
	addr, err := srv.ListenAndServe("127.0.0.1:0")
	if err != nil {
		t.Fatalf("ListenAndServe: %v", err)
	}
	defer srv.Close()

	var wg sync.WaitGroup
	for g := range 8 {
		wg.Add(1)
		go func(id int) {
			defer wg.Done()
			cl, err := Dial(addr)
			if err != nil {
				t.Errorf("Dial(%d): %v", id, err)
				return
			}
			defer cl.Close()

			for i := range 25 {
				key := fmt.Sprintf("k-%d-%d", id, i)
				val := []byte("payload-value")
				if _, err := cl.Do(Request{Op: "SET", Key: key, Value: val}); err != nil {
					t.Errorf("SET: %v", err)
					return
				}
				r, err := cl.Do(Request{Op: "GET", Key: key})
				if err != nil || !r.Found || !bytes.Equal(r.Value, val) {
					t.Errorf("GET mismatch: %+v %v", r, err)
					return
				}
			}
		}(g)
	}
	wg.Wait()
}

func BenchmarkStoreSetGet(b *testing.B) {
	srv := NewServer()
	val := bytes.Repeat([]byte("x"), 64)
	b.ReportAllocs()
	for i := 0; b.Loop(); i++ {
		k := fmt.Sprintf("key:%d", i&1023)
		srv.Set(k, val)
		_, _ = srv.Get(k)
	}
}
