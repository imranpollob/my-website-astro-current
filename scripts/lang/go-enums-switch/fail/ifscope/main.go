package main

import "fmt"

func main() {
	name := "gopher"
	if n := len(name); n > 5 {
		fmt.Println("long:", n)
	}
	fmt.Println(n)
}
