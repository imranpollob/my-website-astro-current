package main

import "fmt"

func main() {
	s := "naïve"
	// show
	r := []rune(s)
	fmt.Println(len(r))
	r[2] = 'i'
	fmt.Println(string(r))
	fmt.Println(s)
	// end
}
