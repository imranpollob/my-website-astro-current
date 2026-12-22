package main

import (
	"bytes"
	"fmt"
	"io"
	"strings"
)

func main() {
	// show
	src := strings.NewReader("hello, gopher")
	var seen bytes.Buffer
	tee := io.TeeReader(src, &seen)
	r := io.LimitReader(tee, 5)
	b, err := io.ReadAll(r)
	// end
	fmt.Printf("%s | %s | %v\n", b, seen.String(), err)
}
