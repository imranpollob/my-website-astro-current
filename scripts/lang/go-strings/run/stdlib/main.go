package main

import (
	"fmt"
	"strings"
)

func main() {
	// show
	s := "  go,rust,zig "
	t := strings.TrimSpace(s)
	p := strings.Split(t, ",")
	fmt.Println(p, len(p))
	fmt.Println(strings.Join(p, " + "))
	fmt.Println(strings.Contains(t, "rust"))
	fmt.Println(strings.ToUpper(t))
	// end
}
