package main

import "fmt"

// show num
type Number interface {
	~int | ~float64
}

// end

func Sum[T Number](s []T) (total T) {
	for _, v := range s {
		total += v
	}
	return total
}

type Celsius float64

func main() {
	temps := []Celsius{1.5, 2}
	// show call
	got := Sum(temps)
	fmt.Printf("%v %T\n", got, got)
	// end
}
