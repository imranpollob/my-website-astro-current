// Package counter counts, with an embedded lock.
package counter

import "sync"

// show type
type Counter struct {
	sync.Mutex
	n int
}

func (c *Counter) Inc() {
	c.Lock()
	defer c.Unlock()
	c.n++
}

// end
