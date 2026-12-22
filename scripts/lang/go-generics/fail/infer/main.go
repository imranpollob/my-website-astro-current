package main

import "fmt"

func Zero[T any]() T {
	var z T
	return z
}

func main() {
	// show
	c := Zero()
	// end
	fmt.Println(c)
}
