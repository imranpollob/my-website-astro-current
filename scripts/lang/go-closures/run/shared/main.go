package main

import "fmt"

// show reset
func reset(nums ...int) {
	nums[0] = 0
}

// end

func main() {
	// show call
	scores := []int{2, 3, 4}
	reset(scores...)
	fmt.Println(scores)
	// end
}
