package main

import (
	"errors"
	"fmt"
	"io"
	"strings"
)

const max = 8

var errTooBig = errors.New("body too big")

func readBody(r io.Reader) error {
	// show
	body, err := io.ReadAll(
		io.LimitReader(r, max+1))
	if err != nil {
		return err
	}
	if len(body) > max {
		return errTooBig
	}
	// end
	fmt.Println("read", string(body))
	return nil
}

// endless never runs out of bytes.
type endless struct{}

func (endless) Read(p []byte) (int, error) {
	for i := range p {
		p[i] = 'a'
	}
	return len(p), nil
}

func main() {
	fmt.Println(readBody(strings.NewReader("small")))
	fmt.Println(readBody(endless{}))

	cut := io.LimitReader(strings.NewReader("pay 1000000"), max)
	b, err := io.ReadAll(cut)
	fmt.Printf("%q %v\n", b, err)
}
