package main

import "fmt"

type State int

const (
	Unknown State = iota
	Placed
	Shipped
)

func (s State) String() string {
	switch s {
	case Placed:
		return "Placed"
	case Shipped:
		return "Shipped"
	}
	return "Unknown"
}

func main() {
	states := []State{Placed, Shipped, Placed}
	// show
	for _, s := range states {
		switch s {
		case Shipped:
			break
		}
		fmt.Println(s)
	}
	// end
}
