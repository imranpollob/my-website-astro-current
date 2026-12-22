package main

import "fmt"

// show types
type User struct{ Name string }

type Admin struct {
	User
	Level int
}

// end

func main() {
	// show make
	a := Admin{Name: "Ana", Level: 2}
	// end
	// show use
	fmt.Println(a.Name, a.User.Name)
	a.Name = "Bo"
	fmt.Println(a.User.Name)
	// end
}
