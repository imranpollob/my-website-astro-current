package main

import (
	"fmt"
	"io"
	"strings"
)

func main() {
	var r io.Reader = strings.NewReader("gophers")
	buf := make([]byte, 4)
	// show
	n, err := r.Read(buf)
	// end
	fmt.Println(n, string(buf[:n]), err)
}
