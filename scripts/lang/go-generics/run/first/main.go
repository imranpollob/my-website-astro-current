package main

import "fmt"

// show func
func First[T any](s []T) T {
	return s[0]
}

// end

func main() {
	// show calls
	a := First([]int{7, 8})
	b := First([]string{"go", "up"})
	// end
	fmt.Println(a, b)
	fmt.Printf("%T %T\n", a, b)
}
