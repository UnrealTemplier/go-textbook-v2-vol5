package step01

import (
	"bufio"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"sync"
)

// Request описывает построчную JSON-команду наивного протокола step01.
type Request struct {
	Op    string `json:"op"`
	Key   string `json:"key"`
	Value []byte `json:"value,omitempty"`
}

// Response описывает JSON-ответ сервера step01.
type Response struct {
	OK    bool   `json:"ok"`
	Found bool   `json:"found,omitempty"`
	Value []byte `json:"value,omitempty"`
	Error string `json:"error,omitempty"`
}

// Server реализует базовый потокобезопасный in-memory KV-сервер с единым мьютексом
// и намеренно простым построчным JSON-протоколом (точка отсчёта для оптимизаций).
type Server struct {
	mu   sync.Mutex
	data map[string][]byte

	ln   net.Listener
	wg   sync.WaitGroup
	quit chan struct{}
}

// NewServer создаёт новый экземпляр наивного сервера.
func NewServer() *Server {
	return &Server{
		data: make(map[string][]byte),
		quit: make(chan struct{}),
	}
}

// ListenAndServe запускает TCP-сервер на указанном адресе (например, "127.0.0.1:0").
func (s *Server) ListenAndServe(addr string) (string, error) {
	ln, err := net.Listen("tcp", addr)
	if err != nil {
		return "", err
	}
	s.ln = ln

	s.wg.Add(1)
	go func() {
		defer s.wg.Done()
		for {
			conn, err := ln.Accept()
			if err != nil {
				select {
				case <-s.quit:
					return
				default:
					return
				}
			}
			s.wg.Add(1)
			go func(c net.Conn) {
				defer s.wg.Done()
				s.handleConn(c)
			}(conn)
		}
	}()

	return ln.Addr().String(), nil
}

// Close останавливает слушатель и дожидается завершения горутин.
func (s *Server) Close() error {
	select {
	case <-s.quit:
	default:
		close(s.quit)
	}
	var err error
	if s.ln != nil {
		err = s.ln.Close()
	}
	s.wg.Wait()
	return err
}

// Set сохраняет копию значения по ключу под глобальным sync.Mutex.
func (s *Server) Set(key string, val []byte) {
	cp := make([]byte, len(val))
	copy(cp, val)

	s.mu.Lock()
	s.data[key] = cp
	s.mu.Unlock()
}

// Get возвращает копию значения и признак наличия ключа.
func (s *Server) Get(key string) ([]byte, bool) {
	s.mu.Lock()
	raw, ok := s.data[key]
	if !ok {
		s.mu.Unlock()
		return nil, false
	}
	cp := make([]byte, len(raw))
	copy(cp, raw)
	s.mu.Unlock()
	return cp, true
}

// Delete удаляет ключ и возвращает true, если он существовал.
func (s *Server) Delete(key string) bool {
	s.mu.Lock()
	_, ok := s.data[key]
	if ok {
		delete(s.data, key)
	}
	s.mu.Unlock()
	return ok
}

func (s *Server) handleConn(conn net.Conn) {
	defer conn.Close()
	scanner := bufio.NewScanner(conn)
	scanner.Buffer(make([]byte, 4096), 4*1024*1024)

	for scanner.Scan() {
		var req Request
		if err := json.Unmarshal(scanner.Bytes(), &req); err != nil {
			s.writeResp(conn, Response{OK: false, Error: err.Error()})
			continue
		}

		switch req.Op {
		case "SET":
			if req.Key == "" {
				s.writeResp(conn, Response{OK: false, Error: "empty key"})
				continue
			}
			s.Set(req.Key, req.Value)
			s.writeResp(conn, Response{OK: true})
		case "GET":
			val, ok := s.Get(req.Key)
			s.writeResp(conn, Response{OK: true, Found: ok, Value: val})
		case "DEL":
			ok := s.Delete(req.Key)
			s.writeResp(conn, Response{OK: true, Found: ok})
		default:
			s.writeResp(conn, Response{OK: false, Error: "unknown op"})
		}
	}
}

func (s *Server) writeResp(w io.Writer, resp Response) {
	b, err := json.Marshal(resp)
	if err != nil {
		return
	}
	_, _ = fmt.Fprintf(w, "%s\n", b)
}

// Client — простой построчный JSON-клиент для step01.
type Client struct {
	conn   net.Conn
	reader *bufio.Scanner
}

// Dial подключается к TCP-адресу сервера step01.
func Dial(addr string) (*Client, error) {
	conn, err := net.Dial("tcp", addr)
	if err != nil {
		return nil, err
	}
	sc := bufio.NewScanner(conn)
	sc.Buffer(make([]byte, 4096), 4*1024*1024)
	return &Client{conn: conn, reader: sc}, nil
}

// Close закрывает TCP-соединение клиента.
func (c *Client) Close() error {
	return c.conn.Close()
}

// Do отправляет один JSON-запрос и дожидается ответа.
func (c *Client) Do(req Request) (Response, error) {
	b, err := json.Marshal(req)
	if err != nil {
		return Response{}, err
	}
	if _, err := fmt.Fprintf(c.conn, "%s\n", b); err != nil {
		return Response{}, err
	}
	if !c.reader.Scan() {
		if err := c.reader.Err(); err != nil {
			return Response{}, err
		}
		return Response{}, errors.New("unexpected EOF")
	}
	var resp Response
	if err := json.Unmarshal(c.reader.Bytes(), &resp); err != nil {
		return Response{}, err
	}
	return resp, nil
}
