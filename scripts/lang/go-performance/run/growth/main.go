// The capacity after each append. A new number means a new array.
package main

import "fmt"

// show
var rows []int

func main() {
	for i := range 9 {
		rows = append(rows, i)
		fmt.Print(cap(rows), " ")
	}
	fmt.Println()
}

// end
