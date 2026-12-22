package main

import (
	"fmt"
	"strings"
)

func main() {
	r := strings.NewReader("gophers")
	buf := make([]byte, 4)
	// show
	for {
		n, err := r.Read(buf)
		fmt.Println(n, string(buf[:n]), err)
		if err != nil {
			break
		}
	}
	// end
}
