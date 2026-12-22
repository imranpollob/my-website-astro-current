package main

import "fmt"

func main() {
	// show
	var v any = 5
	s := v.(string)
	fmt.Println(s)
	// end
}
