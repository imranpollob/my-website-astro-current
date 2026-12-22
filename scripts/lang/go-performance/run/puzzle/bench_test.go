package main

import "testing"

// Sized is the same function with its capacity given up front.
//
// show sized
//
//go:noinline
func squaresSized(n int) []int {
	out := make([]int, 0, n)
	for i := range n {
		out = append(out, i*i)
	}
	return out
}

// end

// show bench
func BenchmarkGrow(b *testing.B) {
	for b.Loop() {
		sink = squares(1000)
	}
}

func BenchmarkSized(b *testing.B) {
	for b.Loop() {
		sink = squaresSized(1000)
	}
}

// end

func TestSameResult(t *testing.T) {
	a, b := squares(1000), squaresSized(1000)
	for i := range a {
		if a[i] != b[i] {
			t.Fatal("differ at", i)
		}
	}
}
