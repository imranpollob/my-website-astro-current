package main

import "fmt"

type User struct{ Name string }

type Admin struct{ User }

// show greet
func greet(u User) {
	fmt.Println("hi", u.Name)
}

// end

func main() {
	a := Admin{User{"Ana"}}
	// show call
	greet(a)
	// end
}
