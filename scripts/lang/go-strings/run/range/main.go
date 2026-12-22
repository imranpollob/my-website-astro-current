package main

import "fmt"

func main() {
	s := "naïve"
	// show
	for i, r := range s {
		fmt.Printf("%d %c\n", i, r)
	}
	// end
}
