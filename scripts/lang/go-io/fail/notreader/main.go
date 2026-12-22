package main

import (
	"fmt"
	"io"
)

func count(r io.Reader) (int64, error) {
	return io.Copy(io.Discard, r)
}

func main() {
	// show
	fmt.Println(count("gopher"))
	// end
}
