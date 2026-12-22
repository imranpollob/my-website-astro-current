package main

import (
	"bytes"
	"fmt"
	"io"
)

// show iface
type ReadWriter interface {
	io.Reader
	io.Writer
}

// end

func main() {
	// show use
	var rw ReadWriter = &bytes.Buffer{}
	fmt.Fprint(rw, "hi")
	b, _ := io.ReadAll(rw)
	fmt.Println(string(b))
	// end
}
