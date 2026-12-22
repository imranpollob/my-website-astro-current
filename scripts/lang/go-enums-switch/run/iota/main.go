package main

import "fmt"

type State int

// show
const (
	Unknown State = iota
	Placed
	Shipped
)

// end

func main() {
	fmt.Println(Unknown, Placed, Shipped)
}
