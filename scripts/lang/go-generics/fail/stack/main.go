package main

type Stack[T any] struct {
	items []T
}

func (s *Stack[T]) Push(v T) {
	s.items = append(s.items, v)
}

func main() {
	var s Stack[int]
	// show
	s.Push("two")
	// end
}
