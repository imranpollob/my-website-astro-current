package main

import "fmt"

func main() {
	score := 72
	// show
	switch {
	case score >= 90:
		fmt.Println("top")
	case score >= 60:
		fmt.Println("pass")
	default:
		fmt.Println("fail")
	}
	// end
}
