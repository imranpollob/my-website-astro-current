package main

import "fmt"

type State int

const (
	Unknown State = iota
	Placed
	Shipped
)

// show
type Order struct {
	ID    int
	State State
}

// end

func main() {
	o := Order{ID: 7} // State not set
	fmt.Println(o.State == Placed)
}
