package main

import "fmt"

type Shape interface{ Area() int }

type Square struct{ Side int }

func (s Square) Area() int { return s.Side * s.Side }

type Rect struct{ W, H int }

func (r Rect) Area() int { return r.W * r.H }

// show func
func Both[T Shape](a, b T) int {
	return a.Area() + b.Area()
}

// end

func main() {
	// show call
	fmt.Println(Both(Square{2}, Rect{2, 3}))
	// end
}
