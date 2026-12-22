package main

import "fmt"

type Square struct{ Side int }
type Rect struct{ W, H int }
type Triangle struct{ Base, H int }

// show iface
type Shape interface{ Area() int }

// end

func (s Square) Area() int { return s.Side * s.Side }
func (r Rect) Area() int   { return r.W * r.H }

// show tri
func (t Triangle) Area() int {
	return t.Base * t.H / 2
}

// end

// show total
func total(shapes []Shape) (sum int) {
	for _, s := range shapes {
		sum += s.Area()
	}
	return sum
}

// end

func main() {
	fmt.Println(total([]Shape{
		Square{2}, Rect{2, 3}, Triangle{4, 3},
	}))
}
