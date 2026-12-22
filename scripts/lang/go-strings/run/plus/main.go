package main

import "fmt"

func main() {
	// show
	parts := []string{"go", "is", "fun"}
	line := ""
	for _, p := range parts {
		line += p
	}
	fmt.Println(line)
	// end
}
