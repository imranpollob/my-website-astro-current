package main

import "fmt"

func main() {
	var v any = 5
	// show
	s, ok := v.(string)
	fmt.Printf("%q %t\n", s, ok)

	n, ok := v.(int)
	fmt.Println(n, ok)
	// end
}
