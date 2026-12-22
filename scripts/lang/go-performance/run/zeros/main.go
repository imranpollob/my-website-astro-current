// make with one number sets the length, not only the capacity.
package main

import "fmt"

func main() {
	// show bad
	a := make([]int, 3)
	a = append(a, 1, 2, 3)
	fmt.Println(a)
	// end

	// show good
	b := make([]int, 0, 3)
	b = append(b, 1, 2, 3)
	fmt.Println(b)
	// end
}
