package main

import "fmt"

// show sum
func sum(nums ...int) int {
	total := 0
	for _, n := range nums {
		total += n
	}
	return total
}

// end

func main() {
	// show
	scores := []int{2, 3, 4}
	fmt.Println(sum(scores...))
	// end
}
