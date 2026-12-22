package main

import (
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"
)

type spy struct{}

// show write
func (spy) Write(p []byte) (int, error) {
	fmt.Println("got", len(p))
	return len(p), nil
}

// end

func main() {
	dir, err := os.MkdirTemp("", "chunks")
	if err != nil {
		log.Fatal(err)
	}
	defer os.RemoveAll(dir)
	path := filepath.Join(dir, "big.bin")
	err = os.WriteFile(path, make([]byte, 100_000), 0o600)
	if err != nil {
		log.Fatal(err)
	}
	f, err := os.Open(path) // 100,000 bytes
	if err != nil {
		log.Fatal(err)
	}
	defer f.Close()
	// show copy
	n, err := io.Copy(spy{}, f)
	// end
	fmt.Println("total", n, err)
}
