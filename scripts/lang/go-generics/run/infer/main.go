package main

import "fmt"

func First[T any](s []T) T {
	return s[0]
}

// show zero
func Zero[T any]() T {
	var z T
	return z
}

// end

func main() {
	nums := []int{7, 8}
	// show calls
	a := First(nums)
	b := First[int](nums)
	c := Zero[int]()
	// end
	fmt.Println(a, b, c)
}
