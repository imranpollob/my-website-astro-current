package main

import "fmt"

// show counter
func counter() func() int {
	n := 0
	return func() int {
		n++
		return n
	}
}

// end

func main() {
	// show calls
	next := counter()
	fmt.Println(next(), next(), next())
	// end
}
