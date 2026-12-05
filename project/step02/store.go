package step02

import (
	"context"
	"sync"
	"time"
)

const numShards = 64

type entry struct {
	value     []byte
	expiresAt time.Time
	hasTTL    bool
}

type shard struct {
	mu   sync.RWMutex
	data map[string]entry
}

// Store реализует шардированное (64 шарда) потокобезопасное хранилище с ленивым
// и фоновым удалением ключей по TTL.
type Store struct {
	shards [numShards]shard
	now    func() time.Time
	wg     sync.WaitGroup
	cancel context.CancelFunc
}

// NewStore создаёт хранилище и при sweepInterval > 0 запускает фоновую очистку TTL.
func NewStore(sweepInterval time.Duration) *Store {
	s := &Store{
		now: time.Now,
	}
	for i := range s.shards {
		s.shards[i].data = make(map[string]entry)
	}
	if sweepInterval > 0 {
		ctx, cancel := context.WithCancel(context.Background())
		s.cancel = cancel
		s.wg.Go(func() {
			s.sweepLoop(ctx, sweepInterval)
		})
	}
	return s
}

// Close останавливает фоновую горутину очистки TTL и ждёт её завершения.
func (s *Store) Close() {
	if s.cancel != nil {
		s.cancel()
	}
	s.wg.Wait()
}

// fnv1a вычисляет 32-битный FNV-1a хеш без аллокаций в куче.
func fnv1a(key string) uint32 {
	const (
		offset32 = 2166136261
		prime32  = 16777619
	)
	var h uint32 = offset32
	for i := 0; i < len(key); i++ {
		h ^= uint32(key[i])
		h *= prime32
	}
	return h
}

func (s *Store) shardFor(key string) *shard {
	return &s.shards[fnv1a(key)&(numShards-1)]
}

// Set записывает ключ со значением и опциональным TTL (ttl <= 0 означает бессрочно).
func (s *Store) Set(key string, val []byte, ttl time.Duration) {
	cp := make([]byte, len(val))
	copy(cp, val)

	var exp time.Time
	hasTTL := ttl > 0
	if hasTTL {
		exp = s.now().Add(ttl)
	}

	sh := s.shardFor(key)
	sh.mu.Lock()
	sh.data[key] = entry{
		value:     cp,
		expiresAt: exp,
		hasTTL:    hasTTL,
	}
	sh.mu.Unlock()
}

// Get возвращает копию значения; протухший ключ лениво удаляется.
func (s *Store) Get(key string) ([]byte, bool) {
	sh := s.shardFor(key)
	now := s.now()

	sh.mu.RLock()
	e, ok := sh.data[key]
	if !ok {
		sh.mu.RUnlock()
		return nil, false
	}
	if e.hasTTL && !now.Before(e.expiresAt) {
		sh.mu.RUnlock()
		sh.mu.Lock()
		// Повторно проверяем под write-lock, чтобы не удалить свежую перезапись.
		if cur, exists := sh.data[key]; exists && cur.hasTTL && !s.now().Before(cur.expiresAt) {
			delete(sh.data, key)
		}
		sh.mu.Unlock()
		return nil, false
	}
	cp := make([]byte, len(e.value))
	copy(cp, e.value)
	sh.mu.RUnlock()
	return cp, true
}

// Delete удаляет ключ из шарда.
func (s *Store) Delete(key string) bool {
	sh := s.shardFor(key)
	sh.mu.Lock()
	_, ok := sh.data[key]
	if ok {
		delete(sh.data, key)
	}
	sh.mu.Unlock()
	return ok
}

// Len возвращает текущее число записей во всех шардах (для тестов и диагностики).
func (s *Store) Len() int {
	total := 0
	for i := range s.shards {
		sh := &s.shards[i]
		sh.mu.RLock()
		total += len(sh.data)
		sh.mu.RUnlock()
	}
	return total
}

func (s *Store) sweepLoop(ctx context.Context, interval time.Duration) {
	ticker := time.NewTicker(interval)
	defer ticker.Stop()

	for {
		select {
		case <-ctx.Done():
			return
		case now := <-ticker.C:
			s.sweepExpired(now)
		}
	}
}

func (s *Store) sweepExpired(now time.Time) {
	for i := range s.shards {
		sh := &s.shards[i]
		sh.mu.Lock()
		for k, e := range sh.data {
			if e.hasTTL && !now.Before(e.expiresAt) {
				delete(sh.data, k)
			}
		}
		sh.mu.Unlock()
	}
}
