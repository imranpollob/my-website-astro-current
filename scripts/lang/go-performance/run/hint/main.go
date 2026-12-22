// Maps and strings.Builder accept a size hint too.
package main

import (
	"fmt"
	"strings"
	"testing"
)

var (
	keepMap map[int]int
	keepStr string
)

func build(m map[int]int) {
	for i := range 1000 {
		m[i] = i
	}
	keepMap = m
}

func join(words []string, hint int) string {
	// show grow
	var b strings.Builder
	b.Grow(hint)
	for _, w := range words {
		b.WriteString(w)
	}
	return b.String()
	// end
}

func main() {
	words := make([]string, 1000)
	for i := range words {
		words[i] = "word"
	}
	plain := testing.AllocsPerRun(100, func() {
		// show plain
		m := map[int]int{}
		// end
		build(m)
	})
	hinted := testing.AllocsPerRun(100, func() {
		// show hinted
		m := make(map[int]int, 1000)
		// end
		build(m)
	})
	fmt.Println("map:", plain, "then", hinted)

	s0 := testing.AllocsPerRun(100, func() {
		keepStr = join(words, 0)
	})
	s1 := testing.AllocsPerRun(100, func() {
		keepStr = join(words, 4000)
	})
	fmt.Println("builder:", s0, "then", s1)
}
