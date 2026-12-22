package main

import "fmt"

type State int

const (
	Unknown State = iota
	Placed
	Shipped
)

// show
func (s State) String() string {
	switch s {
	case Placed:
		return "Placed"
	case Shipped:
		return "Shipped"
	}
	return "Unknown"
}

// end

func main() {
	fmt.Println(Shipped)
}
