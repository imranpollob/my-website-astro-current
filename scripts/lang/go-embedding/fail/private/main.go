package main

import "example.com/go-embedding/run/private/counter"

func main() {
	c := &counter.Counter{}
	// show call
	c.Lock()
	// end
}
