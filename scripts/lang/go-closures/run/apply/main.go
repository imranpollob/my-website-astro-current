package main

import "fmt"

// show apply
func apply(a []int, f func(int) int) {
	for i, n := range a {
		a[i] = f(n)
	}
}

// end

func main() {
	nums := []int{1, 2, 3}
	// show call
	apply(nums, func(n int) int {
		return n * 10
	})
	// end
	fmt.Println(nums)
}
