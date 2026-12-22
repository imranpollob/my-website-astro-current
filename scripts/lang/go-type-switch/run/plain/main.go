package main

import "fmt"

type Money struct{ Dollars int }

func main() {
	fmt.Println(Money{5})
}
