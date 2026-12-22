package main

import (
	"fmt"
	"unicode"
)

func main() {
	name := "éclair"
	// show
	r := []rune(name)
	r[0] = unicode.ToUpper(r[0])
	fmt.Println(string(r))
	// end
}
