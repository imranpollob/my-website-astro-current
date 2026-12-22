package main

import (
	"errors"
	"fmt"
	"io"
	"strings"
	"testing/iotest"
)

func readEverything(r io.Reader) ([]byte, error) {
	var out []byte
	buf := make([]byte, 4)
	for {
		// show
		n, err := r.Read(buf)
		out = append(out, buf[:n]...)
		if errors.Is(err, io.EOF) {
			return out, nil
		}
		if err != nil {
			return out, err
		}
		// end
	}
}

func main() {
	ok := iotest.DataErrReader(
		strings.NewReader("gophers"))
	b, err := readEverything(ok)
	fmt.Println(string(b), err)

	broken := io.MultiReader(
		strings.NewReader("goph"),
		iotest.ErrReader(errors.New("line cut")))
	b, err = readEverything(broken)
	fmt.Println(string(b), err)
}
