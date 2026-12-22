package main

import "fmt"

func main() {
	// show
	var v any = 5
	fmt.Printf("%T %v\n", v, v)
	v = "hi"
	fmt.Printf("%T %v\n", v, v)
	// end
}
