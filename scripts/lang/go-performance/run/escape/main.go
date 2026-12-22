// What stays on the stack, and what moves to the heap.
package main

import "fmt"

// show
type Point struct{ X, Y int }

//
//go:noinline
func byValue() Point {
	p := Point{1, 2}
	return p
}

//go:noinline
func byPointer() *Point {
	q := Point{3, 4}
	return &q
}

// end

func main() {
	a, b := byValue(), byPointer()
	fmt.Println(a.X+a.Y, b.X+b.Y)
}
