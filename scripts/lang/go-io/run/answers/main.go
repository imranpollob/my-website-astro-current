package main

import (
	"fmt"
	"strings"
	"testing/iotest"
)

func main() {
	r := iotest.DataErrReader(
		strings.NewReader("gophers"))
	buf := make([]byte, 4)
	for {
		n, err := r.Read(buf)
		fmt.Println(n, string(buf[:n]), err)
		if err != nil {
			break
		}
	}
}
