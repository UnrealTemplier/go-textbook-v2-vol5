package step06

import (
	"bytes"
	"context"
	"io"
	"net"
	"testing"
)

func TestListenAndWritev(t *testing.T) {
	ln, err := Listen(context.Background(), "127.0.0.1:0")
	if err != nil {
		t.Fatalf("Listen: %v", err)
	}
	defer ln.Close()

	pool := NewBufioPool(4096)
	done := make(chan []byte, 1)

	go func() {
		conn, err := ln.Accept()
		if err != nil {
			done <- nil
			return
		}
		defer conn.Close()

		r := pool.GetReader(conn)
		defer pool.PutReader(r)

		data, _ := io.ReadAll(r)
		done <- data
	}()

	client, err := net.Dial("tcp", ln.Addr().String())
	if err != nil {
		t.Fatalf("Dial: %v", err)
	}
	if tc, ok := client.(*net.TCPConn); ok {
		_ = tc.SetNoDelay(true)
	}

	n, err := WriteBatch(client, []byte("HDR:"), []byte("KEY:"), []byte("VAL"))
	if err != nil || n != 11 {
		t.Fatalf("WriteBatch: n=%d err=%v", n, err)
	}
	_ = client.Close()

	got := <-done
	if !bytes.Equal(got, []byte("HDR:KEY:VAL")) {
		t.Fatalf("unexpected payload: %q", got)
	}
}
