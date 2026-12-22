// A sync.Pool lends out buffers, so each call does not make a new one.
package main

import (
	"bytes"
	"fmt"
	"io"
	"sync"
	"testing"
)

// show
var pool = sync.Pool{
	New: func() any { return new(bytes.Buffer) },
}

func render(w io.Writer, id int) {
	// show use
	b := pool.Get().(*bytes.Buffer)
	b.Reset()
	fmt.Fprintf(b, "block %d\n", id)
	w.Write(b.Bytes())
	pool.Put(b)
	// end
}

// end

func renderNew(w io.Writer, id int) {
	b := new(bytes.Buffer)
	fmt.Fprintf(b, "block %d\n", id)
	w.Write(b.Bytes())
}

func main() {
	fresh := testing.AllocsPerRun(1000, func() {
		renderNew(io.Discard, 7)
	})
	pooled := testing.AllocsPerRun(1000, func() {
		render(io.Discard, 7)
	})
	fmt.Println("pool asks less:", pooled < fresh)
}
