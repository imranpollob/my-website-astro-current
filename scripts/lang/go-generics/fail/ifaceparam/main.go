package main

type Mapper interface {
	Map[U any](func(int) U) []U
}

func main() {}
