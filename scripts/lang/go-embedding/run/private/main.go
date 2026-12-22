package main

import (
	"fmt"

	"example.com/go-embedding/run/private/counter"
)

func main() {
	c := &counter.Counter{}
	fmt.Println(c.Inc())
}
