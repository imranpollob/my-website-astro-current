package main

import (
	"fmt"
	"io"
	"log"
	"os"
)

func show(name string) error {
	// show
	f, err := os.Open(name)
	if err != nil {
		return err
	}
	defer f.Close()
	_, err = io.Copy(os.Stdout, f)
	return err
	// end
}

func main() {
	dir, err := os.MkdirTemp("", "file")
	if err != nil {
		log.Fatal(err)
	}
	defer os.RemoveAll(dir)
	if err := os.Chdir(dir); err != nil {
		log.Fatal(err)
	}
	err = os.WriteFile("notes.txt", []byte("buy milk\n"), 0o600)
	if err != nil {
		log.Fatal(err)
	}
	if err := show("notes.txt"); err != nil {
		log.Fatal(err)
	}
	fmt.Println(show("nope.txt"))
}
