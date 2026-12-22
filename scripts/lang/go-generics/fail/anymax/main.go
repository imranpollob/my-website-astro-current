package main

import "fmt"

// show
func Largest[T any](s []T) T {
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
	fmt.Println(Largest([]int{3, 9, 4}))
}
