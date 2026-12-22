package main

import "fmt"

func main() {
	for _, day := range []string{"Sat", "Sun", "Mon"} {
		// show
		switch day {
		case "Sat", "Sun":
			fmt.Println("rest")
		default:
			fmt.Println("work")
		}
		// end
	}
}
