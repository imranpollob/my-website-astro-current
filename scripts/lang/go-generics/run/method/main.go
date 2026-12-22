package main

import (
	"fmt"
	"strconv"
)

type List[T any] []T

// show method
func (l List[T]) Map[U any](
	f func(T) U,
) (out []U) {
	for _, v := range l {
		out = append(out, f(v))
	}
	return out
}

// end

func main() {
	// show call
	nums := List[int]{1, 2, 3}
	words := nums.Map(strconv.Itoa)
	fmt.Printf("%q\n", words)
	// end
}
