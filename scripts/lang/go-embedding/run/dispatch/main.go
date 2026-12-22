package main

import "fmt"

type User struct{ Name string }

func (u User) Role() string { return "member" }

type Admin struct{ User }

func (a Admin) Role() string { return "admin" }

// show free
type Roler interface {
	Role() string
}

func badge(n string, r Roler) string {
	return n + ": " + r.Role()
}

// end

func main() {
	a := Admin{User{"Ana"}}
	u := User{"Bo"}
	// show calls
	fmt.Println(badge(a.Name, a))
	fmt.Println(badge(u.Name, u))
	// end
}
