package main

import "fmt"

func Has[T comparable](s []T, x T) bool {
	for _, v := range s {
		if v == x {
			return true
		}
	}
	return false
}

func main() {
	rows := [][]int{{1}, {2}}
	// show
	Has(rows, []int{2})
	// end
	fmt.Println(rows)
}
