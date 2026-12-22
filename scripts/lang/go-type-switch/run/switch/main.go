package main

import "fmt"

func describe(v any) {
	// show
	switch x := v.(type) {
	case int:
		fmt.Println("int", x+1)
	case string:
		fmt.Println("length", len(x))
	case nil:
		fmt.Println("nothing")
	default:
		fmt.Printf("other %T\n", x)
	}
	// end
}

func main() {
	// show calls
	describe(5)
	describe("hi")
	describe(nil)
	describe(2.5)
	// end
}
