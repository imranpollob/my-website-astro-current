package main

import "fmt"

type Counter struct{ n int }

// show type
func (c Counter) Show() {
	fmt.Println(c.n)
}

// end

func main() {
	// show call
	c := Counter{}
	show := c.Show
	c.n = 5
	show()
	// end
	fmt.Println(c.n)
}
