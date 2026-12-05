package main

import (
	"flag"
	"fmt"
	"log"
	"net/http"
	_ "net/http/pprof"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/UnrealTemplier/go-textbook-v2-vol5/project/final"
)

func main() {
	addr := flag.String("addr", ":7379", "TCP address for TCBP")
	pprofAddr := flag.String("pprof", "127.0.0.1:6060", "HTTP pprof address (empty to disable)")
	flag.Parse()

	if *pprofAddr != "" {
		go func() {
			log.Printf("pprof listening on http://%s/debug/pprof/", *pprofAddr)
			if err := http.ListenAndServe(*pprofAddr, nil); err != nil {
				log.Printf("pprof server stopped: %v", err)
			}
		}()
	}

	srv := final.NewServer(final.ServerConfig{
		SweepInterval:   5 * time.Second,
		ReadTimeout:     30 * time.Second,
		WriteTimeout:    10 * time.Second,
		FlushEvery:      32,
		SlowThreshold:   25 * time.Millisecond,
		EnableTelemetry: true,
	})
	bound, err := srv.ListenAndServe(*addr)
	if err != nil {
		log.Fatalf("listen %s: %v", *addr, err)
	}
	fmt.Printf("TurboCache TCBP listening on %s\n", bound)

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	<-sigCh

	if err := srv.Close(); err != nil {
		log.Printf("shutdown error: %v", err)
	}
}
