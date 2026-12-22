package main

import "fmt"

type List[T any] []T

func (l List[T]) Map[U any](
	f func(T) U,
) (out []U) {
	for _, v := range l {
		out = append(out, f(v))
	}
	return out
}

// show iface
type Mapper interface {
	Map(func(int) string) []string
}

// end

func main() {
	// show use
	var m Mapper = List[int]{}
	// end
	fmt.Println(m)
}
