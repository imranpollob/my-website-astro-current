package main

import "fmt"

// show user
type User struct{ Name string }

func (u User) Role() string {
	return "member"
}

// end

// show badge
func (u User) Badge() string {
	return u.Name + ": " + u.Role()
}

// end

// show admin
type Admin struct{ User }

func (a Admin) Role() string {
	return "admin"
}

// end

func main() {
	// show make
	a := Admin{User{"Ana"}}
	// end
	// show calls
	fmt.Println(a.Role())
	fmt.Println(a.User.Role())
	fmt.Println(a.Badge())
	// end
}
