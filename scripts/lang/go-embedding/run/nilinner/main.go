package main

import "fmt"

type Store interface {
	Get(k string) string
	Set(k, v string)
}

type mem map[string]string

func (m mem) Get(k string) string { return m[k] }
func (m mem) Set(k, v string)     { m[k] = v }

// show wrap
type logged struct{ Store }

func (l logged) Set(k, v string) {
	fmt.Println("set", k)
	l.Store.Set(k, v)
}

// end

func main() {
	var _ Store = mem{}
	// show calls
	s := logged{}
	fmt.Println(s.Get("a"))
	// end
}
