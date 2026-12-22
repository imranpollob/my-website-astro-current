package main

import "fmt"

// show type
type User struct{ Name string }

func (u *User) String() string {
	return "user " + u.Name
}

// end

func main() {
	// show print
	u := User{"Ana"}
	fmt.Println(u)
	fmt.Println(&u)
	// end
}
