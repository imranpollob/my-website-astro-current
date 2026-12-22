package main

import "fmt"

type Server struct{ port int }

// show option
type Option func(*Server)

func WithPort(p int) Option {
	return func(s *Server) {
		s.port = p
	}
}

// end

// show new
func NewServer(opts ...Option) Server {
	s := Server{port: 8080}
	for _, opt := range opts {
		opt(&s)
	}
	return s
}

// end

func main() {
	// show call
	a := NewServer()
	b := NewServer(WithPort(9000))
	fmt.Println(a.port, b.port)
	// end
}
