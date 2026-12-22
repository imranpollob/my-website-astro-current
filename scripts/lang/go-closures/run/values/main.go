package main

import "fmt"

func double(n int) int { return n * 2 }
func square(n int) int { return n * n }

func main() {
	// show
	op := double
	fmt.Println(op(5))
	op = square
	fmt.Println(op(5))
	// end
}
