package main

import "fmt"

func main() {
	// show
	s := "naïve"
	b := []byte(s)
	b[0] = 'N'
	fmt.Println(s)
	fmt.Println(string(b))
	// end
}
