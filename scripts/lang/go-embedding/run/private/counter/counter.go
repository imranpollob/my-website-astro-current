// Package counter counts, with a private lock.
package counter

import "sync"

// show type
type Counter struct {
	mu sync.Mutex
	n  int
}

// end

func (c *Counter) Inc() int {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.n++
	return c.n
}
