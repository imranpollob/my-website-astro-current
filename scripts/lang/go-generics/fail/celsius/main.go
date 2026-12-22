package main

import "fmt"

type Number interface {
	int | float64
}

func Sum[T Number](s []T) (total T) {
	for _, v := range s {
		total += v
	}
	return total
}

// show
type Celsius float64

// end

func main() {
	// show call
	temps := []Celsius{1.5, 2}
	fmt.Println(Sum(temps))
	// end
}
