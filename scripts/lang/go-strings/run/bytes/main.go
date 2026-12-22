package main

import "fmt"

func main() {
	s := "naïve"
	// show
	fmt.Println([]byte(s))
	// end
	for _, t := range []string{"a", "ï", "€", "🌍"} {
		fmt.Println(t, len(t), []byte(t))
	}
}
