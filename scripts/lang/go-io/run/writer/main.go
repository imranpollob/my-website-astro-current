package main

import (
	"bytes"
	"fmt"
	"io"
	"os"
	"strings"
)

// show func
func greet(w io.Writer) {
	fmt.Fprint(w, "hello")
}

// end

func main() {
	var buf bytes.Buffer
	var sb strings.Builder
	// show calls
	greet(os.Stdout)
	greet(&buf)
	greet(&sb)
	// end
	fmt.Println()
	fmt.Println("buffer:", buf.String())
	fmt.Println("builder:", sb.String())
}
