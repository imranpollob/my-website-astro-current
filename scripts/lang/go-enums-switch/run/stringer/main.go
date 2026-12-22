package main

import "fmt"

// show
//go:generate stringer -type=State

type State int

const (
	Unknown State = iota
	Placed
	Shipped
)

// end

func main() {
	fmt.Println(Shipped, State(9))
}
