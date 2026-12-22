package main

import (
	"fmt"
	"maps"
	"slices"
)

func main() {
	// show nums
	nums := []int{3, 1, 2}
	slices.Sort(nums)
	fmt.Println(nums, slices.Max(nums))
	fmt.Println(slices.Contains(nums, 2))
	// end
	// show keys
	age := map[string]int{"bo": 30, "al": 25}
	keys := slices.Sorted(maps.Keys(age))
	fmt.Println(keys)
	// end
}
