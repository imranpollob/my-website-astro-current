package main

import "fmt"

func main() {
	var v any = 5
	// show
	switch x := v.(type) {
	case int, float64:
		fmt.Println(x + 1)
	}
	// end
}
