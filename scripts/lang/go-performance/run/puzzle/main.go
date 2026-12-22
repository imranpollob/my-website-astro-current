// The hook: how many times does this ask the heap for memory?
package main

import (
	"fmt"
	"testing"
)

// Not inlined, so the test and the benchmark compile it the same way.
//
// show
//
//go:noinline
func squares(n int) []int {
	var out []int
	for i := range n {
		out = append(out, i*i)
	}
	return out
}

// end

var sink []int

func main() {
	allocs := testing.AllocsPerRun(100, func() {
		sink = squares(1000)
	})
	fmt.Println(len(sink), "items,", allocs, "allocations")
}
