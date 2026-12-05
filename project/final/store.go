package final

import (
	"context"
	"sync"
	"sync/atomic"
	"time"
	"unsafe"
)

const (
	numShards     = 64
	cacheLineSize = 64
)

type cacheEntry struct {
	value     []byte
	expiresAt int64 // UnixNano, 0 если без TTL
}

type cacheShard struct {
	mu   sync.RWMutex
	data map[string]cacheEntry
	hits atomic.Uint64
	miss atomic.Uint64
	_    [cacheLineSize]byte
}

// Store — финальное шардированное KV-хранилище TurboCache с выравниванием шардов
// по кэш-линиям, zero-alloc lookup и фоновой очисткой TTL.
type Store struct {
	shards [numShards]cacheShard
	wg     sync.WaitGroup
	cancel context.CancelFunc
}

// NewStore создаёт 64-шардовое хранилище и при sweepInterval > 0 запускает фоновый TTL sweep.
func NewStore(sweepInterval time.Duration) *Store {
	s := &Store{}
	for i := range s.shards {
		s.shards[i].data = make(map[string]cacheEntry, 64)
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

// Close завершает фоновую очистку TTL.
func (s *Store) Close() {
	if s.cancel != nil {
		s.cancel()
	}
	s.wg.Wait()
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

// unsafeView создаёт временную строку поверх key без аллокации в куче.
// Использовать исключительно для чтения/поиска в map внутри текущей блокировки.
func unsafeView(b []byte) string {
	if len(b) == 0 {
		return ""
	}
	return unsafe.String(unsafe.SliceData(b), len(b))
}

// Set сохраняет копию value по ключу key с опциональным TTL.
func (s *Store) Set(key, val []byte, ttl time.Duration) {
	sh := &s.shards[fnv1aBytes(key)&(numShards-1)]
	var exp int64
	if ttl > 0 {
		exp = time.Now().Add(ttl).UnixNano()
	}

	sh.mu.Lock()
	// При обновлении существующего ключа переиспользуем его слайс-буфер, если хватает cap!
	if cur, ok := sh.data[unsafeView(key)]; ok && cap(cur.value) >= len(val) {
		buf := cur.value[:len(val)]
		copy(buf, val)
		cur.value = buf
		cur.expiresAt = exp
		sh.data[unsafeView(key)] = cur
		sh.mu.Unlock()
		return
	}
	keyCopy := string(key)
	valCopy := make([]byte, len(val))
	copy(valCopy, val)
	sh.data[keyCopy] = cacheEntry{
		value:     valCopy,
		expiresAt: exp,
	}
	sh.mu.Unlock()
}

// GetAppend дописывает значение ключа в dst (zero-alloc на стороне ответа) и возвращает (newDst, ok).
func (s *Store) GetAppend(key, dst []byte) ([]byte, bool) {
	sh := &s.shards[fnv1aBytes(key)&(numShards-1)]
	sh.mu.RLock()
	e, ok := sh.data[unsafeView(key)]
	if !ok {
		sh.mu.RUnlock()
		sh.miss.Add(1)
		return dst, false
	}
	if e.expiresAt > 0 && time.Now().UnixNano() >= e.expiresAt {
		sh.mu.RUnlock()
		sh.mu.Lock()
		if cur, exists := sh.data[unsafeView(key)]; exists && cur.expiresAt > 0 && time.Now().UnixNano() >= cur.expiresAt {
			delete(sh.data, unsafeView(key))
		}
		sh.mu.Unlock()
		sh.miss.Add(1)
		return dst, false
	}
	dst = append(dst, e.value...)
	sh.mu.RUnlock()
	sh.hits.Add(1)
	return dst, true
}

// Delete удаляет ключ из шарда.
func (s *Store) Delete(key []byte) bool {
	sh := &s.shards[fnv1aBytes(key)&(numShards-1)]
	sh.mu.Lock()
	_, ok := sh.data[unsafeView(key)]
	if ok {
		delete(sh.data, unsafeView(key))
	}
	sh.mu.Unlock()
	return ok
}

// Stats возвращает суммарные попадания и промахи.
func (s *Store) Stats() (hits, misses uint64) {
	for i := range s.shards {
		hits += s.shards[i].hits.Load()
		misses += s.shards[i].miss.Load()
	}
	return hits, misses
}

func (s *Store) sweepLoop(ctx context.Context, interval time.Duration) {
	ticker := time.NewTicker(interval)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case now := <-ticker.C:
			nowNano := now.UnixNano()
			for i := range s.shards {
				sh := &s.shards[i]
				sh.mu.Lock()
				for k, e := range sh.data {
					if e.expiresAt > 0 && nowNano >= e.expiresAt {
						delete(sh.data, k)
					}
				}
				sh.mu.Unlock()
			}
		}
	}
}
