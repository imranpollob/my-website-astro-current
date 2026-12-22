package main

import (
	"fmt"
	"slices"
)

func reset(nums ...int) {
	nums[0] = 0
}

func main() {
	scores := []int{2, 3, 4}
	// show
	reset(slices.Clone(scores)...)
	// end
	fmt.Println(scores)
}
