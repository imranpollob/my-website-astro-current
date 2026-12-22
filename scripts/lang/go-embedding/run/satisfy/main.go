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

// show iface
type Badger interface {
	Badge() string
}

// end

func main() {
	a := Admin{User{"Ana"}}
	// show use
	var b Badger = a
	fmt.Println(b.Badge())
	// end
	fmt.Println(a.Role())
}
