package main

import "fmt"

type State int

const (
	Unknown State = iota
	Placed
	Shipped
	Delivered // added later
)

func main() {
	s := Delivered
	// show
	switch s {
	case Placed:
		fmt.Println("pack it")
	case Shipped:
		fmt.Println("track it")
	default:
		fmt.Println("no rule for", int(s))
	}
	// end
	fmt.Println("next order")
}
