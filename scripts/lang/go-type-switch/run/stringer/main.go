package main

import "fmt"

// show type
type Money struct{ Dollars int }

func (m Money) String() string {
	return fmt.Sprint("$", m.Dollars)
}

// end

func main() {
	// show print
	m := Money{5}
	fmt.Println(m)
	// end
}
