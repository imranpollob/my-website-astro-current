// A borrowed buffer still holds what the last user wrote.
package main

import (
	"bytes"
	"fmt"
	"runtime"
	"sync"
)

var pool = sync.Pool{
	New: func() any { return new(bytes.Buffer) },
}

// show
func greet(name string) string {
	b := pool.Get().(*bytes.Buffer)
	defer pool.Put(b)
	b.WriteString("hi " + name + ";")
	return b.String()
}

// end

func greetClean(name string) string {
	b := pool.Get().(*bytes.Buffer)
	defer pool.Put(b)
	// show fix
	b.Reset()
	// end
	b.WriteString("hi " + name + ";")
	return b.String()
}

func main() {
	runtime.GOMAXPROCS(1) // one processor, so Put then Get finds it
	// show calls
	fmt.Println(greet("ann"))
	fmt.Println(greet("bob"))
	// end
	fmt.Println(greetClean("bob"))
}
