package step05

import (
	"sync"
	"sync/atomic"
)

const (
	numShards     = 64
	cacheLineSize = 64
)

// CounterUnpadded упакован плотно: соседние счётчики разных воркеров
// попадают в одну 64-байтную кэш-линию и вызывают False Sharing.
type CounterUnpadded struct {
	Value atomic.Uint64
}

// CounterPadded изолирован в собственной 64-байтной кэш-линии.
type CounterPadded struct {
	Value atomic.Uint64
	_     [cacheLineSize - 8]byte
}

// PaddedShard изолирует RWMutex, мапу и счётчики каждого шарда
// в отдельных кэш-линиях, чтобы ядра не сбрасывали кэш друг друга при параллельной записи.
type PaddedShard struct {
	mu   sync.RWMutex
	data map[string][]byte
	hits atomic.Uint64
	miss atomic.Uint64
	_    [cacheLineSize]byte
}

// Store содержит шарды с cache-line padding и разделённые счётчики.
type Store struct {
	shards [numShards]PaddedShard
}

// NewStore инициализирует 64 шарда с изолированными кэш-линиями.
func NewStore() *Store {
	s := &Store{}
	for i := range s.shards {
		s.shards[i].data = make(map[string][]byte)
	}
	return s
}

func fnv1aBytes(b []byte) uint32 {
	const (
		offset32 = 2166136261
		prime32  = 16777619
	)
	var h uint32 = offset32
	for _, c := range b {
		h ^= uint32(c)
		h *= prime32
	}
	return h
}

// Set записывает копию значения в соответствующий шард.
func (s *Store) Set(key string, val []byte) {
	sh := &s.shards[fnv1aBytes([]byte(key))&(numShards-1)]
	cp := make([]byte, len(val))
	copy(cp, val)

	sh.mu.Lock()
	sh.data[key] = cp
	sh.mu.Unlock()
}

// Get читает значение и обновляет счётчики попаданий/промахов строго внутри своего шарда.
func (s *Store) Get(key string) ([]byte, bool) {
	sh := &s.shards[fnv1aBytes([]byte(key))&(numShards-1)]
	sh.mu.RLock()
	raw, ok := sh.data[key]
	sh.mu.RUnlock()
	if !ok {
		sh.miss.Add(1)
		return nil, false
	}
	sh.hits.Add(1)
	return raw, true
}

// Stats возвращает суммарные hits и misses по всем шардам.
func (s *Store) Stats() (hits, misses uint64) {
	for i := range s.shards {
		hits += s.shards[i].hits.Load()
		misses += s.shards[i].miss.Load()
	}
	return hits, misses
}
