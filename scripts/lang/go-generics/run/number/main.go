package main

import "fmt"

// show num
type Number interface {
	int | float64
}

// end

// show sum
func Sum[T Number](s []T) (total T) {
	for _, v := range s {
		total += v
	}
	return total
}

// end

func main() {
	fmt.Println(Sum([]int{1, 2, 3}))
	fmt.Println(Sum([]float64{1.5, 2}))
}
