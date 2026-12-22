package main

import "fmt"

func main() {
	// show
	var v any = 5
	n := v.(int)
	fmt.Println(n + 1)
	// end
}
