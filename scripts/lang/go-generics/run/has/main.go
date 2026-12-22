package main

import "fmt"

// show func
func Has[T comparable](s []T, x T) bool {
	for _, v := range s {
		if v == x {
			return true
		}
	}
	return false
}

// end

type Point struct{ X, Y int }

func main() {
	fmt.Println(Has([]string{"a", "b"}, "b"))
	fmt.Println(Has([]Point{{1, 2}}, Point{1, 2}))
}
