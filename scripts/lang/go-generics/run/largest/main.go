package main

import (
	"cmp"
	"fmt"
)

// show func
func Largest[T cmp.Ordered](s []T) T {
	m := s[0]
	for _, v := range s {
		if v > m {
			m = v
		}
	}
	return m
}

// end

func main() {
	// show calls
	fmt.Println(Largest([]int{3, 9, 4}))
	fmt.Println(Largest([]string{"fig", "kiwi"}))
	// end
}
