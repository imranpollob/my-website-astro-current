package main

import (
	"fmt"
	"strings"
)

func main() {
	// show
	name := "éclair"
	first := strings.ToUpper(name[:1])
	bad := first + name[1:]
	fmt.Printf("%q\n", bad)
	// end
}
