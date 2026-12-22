package main

import "fmt"

// show money
type Money struct{ Dollars int }

func (m Money) String() string {
	return fmt.Sprint("$", m.Dollars)
}

// end

func first(v any) {
	// show switch
	switch v.(type) {
	case fmt.Stringer:
		fmt.Println("describes itself")
	case Money:
		fmt.Println("money")
	}
	// end
}

func main() {
	first(Money{5})
}
