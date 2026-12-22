package main

import (
	"fmt"
	"strings"
	"testing/iotest"
)

func main() {
	// last bytes and EOF arrive together
	r := iotest.DataErrReader(
		strings.NewReader("gophers"))
	buf := make([]byte, 4)
	// show
	for {
		n, err := r.Read(buf)
		if err != nil {
			break
		}
		fmt.Print(string(buf[:n]))
	}
	// end
	fmt.Println()
}
