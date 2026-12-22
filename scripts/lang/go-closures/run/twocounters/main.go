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
	a := counter()
	b := counter()
	fmt.Println(a(), a(), b())
	// end
}
