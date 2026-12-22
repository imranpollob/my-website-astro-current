package main

import (
	"io"
	"testing"
)

func BenchmarkNewBuffer(b *testing.B) {
	for b.Loop() {
		renderNew(io.Discard, 7)
	}
}

func BenchmarkPool(b *testing.B) {
	for b.Loop() {
		render(io.Discard, 7)
	}
}
