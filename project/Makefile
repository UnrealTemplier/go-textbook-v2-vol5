.PHONY: test bench bench-compare

test:
	go vet ./...
	go test -race -count=1 ./...

bench:
	go test -bench='Benchmark(Store|TCP)' -benchmem -count=3 ./final
	go test -bench='BenchmarkCounters' -benchmem -count=3 ./step05

bench-compare:
	go test -bench=. -benchmem -count=5 ./final
