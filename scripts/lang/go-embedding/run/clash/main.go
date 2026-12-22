package main

import "fmt"

// show types
type Camera struct{}
type Radio struct{}

func (Camera) Start() { fmt.Println("lens") }
func (Radio) Start()  { fmt.Println("waves") }

type Phone struct {
	Camera
	Radio
}

// end

func main() {
	var p Phone
	// show calls
	p.Camera.Start()
	p.Radio.Start()
	// end
}
