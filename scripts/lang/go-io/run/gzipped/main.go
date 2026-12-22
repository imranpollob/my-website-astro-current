package main

import (
	"bytes"
	"compress/gzip"
	"fmt"
	"io"
	"log"
)

func unzip(z []byte) {
	zr, err := gzip.NewReader(bytes.NewReader(z))
	if err != nil {
		log.Fatal(err)
	}
	defer zr.Close()
	b, err := io.ReadAll(zr)
	fmt.Printf("%q %v\n", b, err)
}

func main() {
	var out bytes.Buffer
	// show
	zw := gzip.NewWriter(&out)
	fmt.Fprint(zw, "hello gopher")
	// end
	unzip(out.Bytes()) // not closed yet
	// show close
	if err := zw.Close(); err != nil {
		log.Fatal(err)
	}
	// end
	unzip(out.Bytes())
}
