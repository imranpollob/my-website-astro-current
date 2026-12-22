package main

import "fmt"

// show ints
func maxInt(s []int) int {
	m := s[0]
	for _, v := range s {
		if v > m {
			m = v
		}
	}
	return m
}

// end

func maxFloat(s []float64) float64 {
	m := s[0]
	for _, v := range s {
		if v > m {
			m = v
		}
	}
	return m
}

func main() {
	fmt.Println(maxInt([]int{3, 9, 4}))
	fmt.Println(maxFloat([]float64{2.5, 1.5}))
}
