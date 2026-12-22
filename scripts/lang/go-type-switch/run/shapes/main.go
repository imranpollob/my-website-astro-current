package main

import "fmt"

type Square struct{ Side int }
type Rect struct{ W, H int }
type Triangle struct{ Base, H int }

// show area
func area(s any) int {
	switch x := s.(type) {
	case Square:
		return x.Side * x.Side
	case Rect:
		return x.W * x.H
	}
	return 0
}

// end

func main() {
	shapes := []any{
		Square{2}, Rect{2, 3}, Triangle{4, 3},
	}
	total := 0
	for _, s := range shapes {
		total += area(s)
	}
	fmt.Println(total)
}
