package step03

import (
	"runtime"
	"sync"
	"sync/atomic"
	"weak"
)

const (
	numShards  = 64
	maxPoolCap = 64 * 1024
)

// BufferPool переиспользует []byte без возврата раздутых буферов в пул.
type BufferPool struct {
	pool sync.Pool
}

// NewBufferPool создаёт пул буферов со стартовой ёмкостью initCap.
func NewBufferPool(initCap int) *BufferPool {
	return &BufferPool{
		pool: sync.Pool{
			New: func() any {
				b := make([]byte, 0, initCap)
				return &b
			},
		},
	}
}

// Acquire берёт буфер нулевой длины с сохранённой ёмкостью.
func (p *BufferPool) Acquire() *[]byte {
	bp := p.pool.Get().(*[]byte)
	*bp = (*bp)[:0]
	return bp
}

// Release возвращает буфер в пул, если он не превышает порог maxPoolCap.
func (p *BufferPool) Release(bp *[]byte) {
	if bp == nil || cap(*bp) > maxPoolCap {
		return
	}
	*bp = (*bp)[:0]
	p.pool.Put(bp)
}

// slotMeta не содержит указателей (noscan), поэтому GC не обходит его поля.
type slotMeta struct {
	offset uint32
	length uint32
	gen    uint32
}

// CacheDescriptor хранит лёгкую обёртку метаданных, отслеживаемую через weak.Pointer
// и освобождаемую обратным вызовом runtime.AddCleanup без удерживания объекта от GC.
type CacheDescriptor struct {
	KeyID uint64
}

// WeakIndex хранит слабые ссылки на дескрипторы и счётчик реально сработавших очисток.
type WeakIndex struct {
	mu       sync.Mutex
	items    map[uint64]weak.Pointer[CacheDescriptor]
	cleaned  atomic.Int64
	arena    []byte
	slots    []slotMeta
	arenaCap int
}

// NewWeakIndex создаёт индекс с предаллоцированной плоской ареной байтов (noscan).
func NewWeakIndex(arenaBytes int) *WeakIndex {
	return &WeakIndex{
		items:    make(map[uint64]weak.Pointer[CacheDescriptor]),
		arena:    make([]byte, 0, arenaBytes),
		arenaCap: arenaBytes,
	}
}

// PutBlob записывает значение в плоский []byte (без указателей) и возвращает индекс слота.
func (w *WeakIndex) PutBlob(val []byte) int {
	w.mu.Lock()
	defer w.mu.Unlock()
	off := len(w.arena)
	w.arena = append(w.arena, val...)
	w.slots = append(w.slots, slotMeta{
		offset: uint32(off),
		length: uint32(len(val)),
		gen:    1,
	})
	return len(w.slots) - 1
}

// ReadBlob копирует данные слота в переданный буфер dst без новой аллокации.
func (w *WeakIndex) ReadBlob(slot int, dst []byte) ([]byte, bool) {
	w.mu.Lock()
	defer w.mu.Unlock()
	if slot < 0 || slot >= len(w.slots) {
		return dst, false
	}
	m := w.slots[slot]
	end := int(m.offset) + int(m.length)
	if end > len(w.arena) {
		return dst, false
	}
	return append(dst[:0], w.arena[m.offset:end]...), true
}

// RegisterDescriptor регистрирует дескриптор в weak-таблице и вешает AddCleanup.
func (w *WeakIndex) RegisterDescriptor(keyID uint64) *CacheDescriptor {
	d := &CacheDescriptor{KeyID: keyID}
	wp := weak.Make(d)

	w.mu.Lock()
	w.items[keyID] = wp
	w.mu.Unlock()

	runtime.AddCleanup(d, func(id uint64) {
		w.mu.Lock()
		if cur, ok := w.items[id]; ok && cur.Value() == nil {
			delete(w.items, id)
		}
		w.mu.Unlock()
		w.cleaned.Add(1)
	}, keyID)

	return d
}

// LookupDescriptor возвращает живой дескриптор или nil, если GC уже собрал его.
func (w *WeakIndex) LookupDescriptor(keyID uint64) *CacheDescriptor {
	w.mu.Lock()
	wp, ok := w.items[keyID]
	w.mu.Unlock()
	if !ok {
		return nil
	}
	return wp.Value()
}

// CleanedCount возвращает количество сработавших AddCleanup-колбэков.
func (w *WeakIndex) CleanedCount() int64 {
	return w.cleaned.Load()
}
