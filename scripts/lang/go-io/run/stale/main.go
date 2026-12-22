package main

import (
	"fmt"
	"strings"
)

func main() {
	// show
	r := strings.NewReader("gophers")
	buf := make([]byte, 4)
	for {
		_, err := r.Read(buf)
		if err != nil {
			break
		}
		fmt.Printf("%s\n", buf)
	}
	// end
}
