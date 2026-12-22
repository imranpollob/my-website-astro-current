package main

import (
	"bytes"
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"
	"strings"
)

// show func
func count(r io.Reader) (int64, error) {
	return io.Copy(io.Discard, r)
}

// end

func main() {
	dir, err := os.MkdirTemp("", "count")
	if err != nil {
		log.Fatal(err)
	}
	defer os.RemoveAll(dir)
	path := filepath.Join(dir, "notes.txt")
	err = os.WriteFile(path, []byte("hello, file"), 0o600)
	if err != nil {
		log.Fatal(err)
	}
	f, err := os.Open(path)
	if err != nil {
		log.Fatal(err)
	}
	defer f.Close()

	for _, r := range []io.Reader{
		strings.NewReader("gopher"),
		bytes.NewBufferString("go"),
		f,
	} {
		n, err := count(r)
		fmt.Println(n, err)
	}

	// show fix
	n, err := count(strings.NewReader("gopher"))
	// end
	fmt.Println(n, err)
}
