package main

import "fmt"

func main() {
	n := 1
	// show
	switch n {
	case 1:
		fmt.Println("one")
		fallthrough
	case 2:
		fmt.Println("two")
	case 3:
		fmt.Println("three")
	}
	// end
}
