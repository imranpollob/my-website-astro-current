package main

import (
	"fmt"
	"unicode/utf8"
)

func main() {
	s := "naïve"
	// show
	r := 'ï'
	fmt.Println(r)
	fmt.Printf("%c %T\n", r, r)
	n := utf8.RuneCountInString(s)
	fmt.Println(n)
	// end
	// one symbol on screen, two runes
	fmt.Println(utf8.RuneCountInString("a\u0300"))
}
