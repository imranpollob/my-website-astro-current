package main

import "fmt"

type User struct {
	Name string
	Age  int
}

func (u User) String() string {
	return "user " + u.Name
}

func main() {
	// show
	u := User{"Ana", 30}
	fmt.Printf("%v\n", u)
	fmt.Printf("%+v\n", u)
	fmt.Printf("%#v\n", u)
	fmt.Printf("%T\n", u)
	fmt.Printf("%q\n", u.Name)
	// end
}
