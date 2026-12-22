package main

import "fmt"

func main() {
	// show
	msg := "hi"
	greet := func() {
		fmt.Println(msg)
	}
	msg = "bye"
	greet()
	// end
}
