package main

import "fmt"

// show
type State int

const (
	Unknown State = 0
	Placed  State = 1
	Shipped State = 2
)

// end

func main() {
	s := Shipped
	fmt.Println(s)
	s = State(7) // compiles: nothing limits the values
	fmt.Println(s)
}
