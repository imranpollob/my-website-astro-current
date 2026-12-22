package main

import "fmt"

func main() {
	name := "gopher"
	// show
	if n := len(name); n > 5 {
		fmt.Println("long:", n)
	} else {
		fmt.Println("short:", n)
	}
	// end

	switch n := len(name); {
	case n > 5:
		fmt.Println("long")
	}
}
