package main

import "fmt"

// show type
type Counter struct{ n int }

func (c *Counter) Inc() { c.n++ }

// end

func main() {
	// show call
	var c Counter
	inc := c.Inc
	inc()
	inc()
	fmt.Println(c.n)
	// end
}
