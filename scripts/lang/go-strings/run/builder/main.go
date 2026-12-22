package main

import (
	"fmt"
	"strings"
)

func main() {
	parts := []string{"go", "is", "fun"}
	// show
	var b strings.Builder
	for _, p := range parts {
		b.WriteString(p)
	}
	fmt.Println(b.String())
	// end
}
