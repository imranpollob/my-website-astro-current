package main

import (
	"fmt"
	"unicode/utf8"
)

func main() {
	s := "naïve"
	// show
	bad := s[:3]
	good := s[:4]
	fmt.Printf("%q\n", bad)
	fmt.Printf("%q\n", good)
	// end
	fmt.Println(utf8.ValidString(bad), utf8.ValidString(good))
}
