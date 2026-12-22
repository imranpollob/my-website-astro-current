package main

import "fmt"

type User struct{ Name string }

type Admin struct{ User }

func greet(u User) {
	fmt.Println("hi", u.Name)
}

func main() {
	a := Admin{User{"Ana"}}
	// show call
	greet(a.User)
	// end
}
