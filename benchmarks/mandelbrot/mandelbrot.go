// mandelbrot.go -- Mandelbrot escape-time checksum in Go.
// 400x400 grid over [-2,1] x [-1.5,1.5], max 200 iterations.
// Same output as the other versions.
package main

import "fmt"

func main() {
	const w, h, maxIter = 400, 400, 200
	var totalIters uint64
	var escaped int64
	for py := 0; py < h; py++ {
		y := -1.5 + 3.0*float64(py)/399.0
		for px := 0; px < w; px++ {
			x := -2.0 + 3.0*float64(px)/399.0
			var zx, zy float64
			iter := 0
			for iter < maxIter && zx*zx+zy*zy <= 4.0 {
				nx := zx*zx - zy*zy + x
				zy = 2.0*zx*zy + y
				zx = nx
				iter++
			}
			totalIters += uint64(iter)
			if iter < maxIter {
				escaped++
			}
		}
	}
	fmt.Printf("iters=%d escaped=%d\n", totalIters, escaped)
}
