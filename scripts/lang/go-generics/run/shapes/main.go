package main

import "fmt"

// show iface
type Shape interface{ Area() int }

// end

type Square struct{ Side int }

func (s Square) Area() int { return s.Side * s.Side }

type Rect struct{ W, H int }

func (r Rect) Area() int { return r.W * r.H }

// show total
func Total(s []Shape) (sum int) {
	for _, v := range s {
		sum += v.Area()
	}
	return sum
}

// end

func main() {
	// show call
	all := []Shape{Square{2}, Rect{2, 3}}
	fmt.Println(Total(all))
	// end
}
