// Count the collector's cycles for the same work at different settings.
package main

import (
	"fmt"
	"runtime"
	"runtime/debug"
)

var (
	live [][]byte
	temp []byte
)

func cycles(percent int) uint32 {
	debug.SetGCPercent(percent)
	runtime.GC()
	var before, after runtime.MemStats
	runtime.ReadMemStats(&before)
	for range 200_000 {
		temp = make([]byte, 4<<10) // 4 KiB of garbage
	}
	runtime.ReadMemStats(&after)
	return after.NumGC - before.NumGC
}

func main() {
	for range 16 << 10 {
		live = append(live, make([]byte, 1<<10)) // 16 MiB stays alive
	}
	low, mid, high := cycles(50), cycles(100), cycles(200)
	fmt.Println("GOGC=50 :", low)
	fmt.Println("GOGC=100:", mid)
	fmt.Println("GOGC=200:", high)
}
