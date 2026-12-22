package main

import "fmt"

func main() {
	// show
	x := 1
	defer fmt.Println("args:", x)
	defer func() {
		fmt.Println("closure:", x)
	}()
	x = 2
	// end
}
