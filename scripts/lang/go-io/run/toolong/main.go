package main

import (
	"bufio"
	"fmt"
	"strings"
)

func main() {
	long := strings.Repeat("x", 70_000)
	r := strings.NewReader("ok\n" + long + "\nlast")
	sc := bufio.NewScanner(r)
	// show
	for sc.Scan() {
		fmt.Println(sc.Text())
	}
	if err := sc.Err(); err != nil {
		fmt.Println(err)
	}
	// end
}
