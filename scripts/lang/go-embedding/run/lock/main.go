package main

import (
	"fmt"

	"example.com/go-embedding/run/lock/counter"
)

func main() {
	// show calls
	c := &counter.Counter{}
	c.Lock() // any caller can
	c.Inc()  // waits forever
	// end
	fmt.Println("done")
}
