// picalc.go -- Pi hex digits via the BBP formula in Go.
// First 1000 hex digits of pi's fractional part (f64 BBP
// digit extraction), then their SHA-256.
// Same output as the other versions.
package main

import (
	"crypto/sha256"
	"fmt"
	"math"
)

func powmod16(exp0 int64, m0 float64) float64 {
	result := 1.0
	base := math.Mod(16.0, m0)
	e := exp0
	for e > 0 {
		if e%2 == 1 {
			result = math.Mod(result*base, m0)
		}
		base = math.Mod(base*base, m0)
		e /= 2
	}
	return result
}

func series(j int64, n int64) float64 {
	s := 0.0
	for k := int64(0); k <= n; k++ {
		m := 8.0*float64(k) + float64(j)
		s += powmod16(n-k, m) / m
		s -= math.Floor(s)
	}
	p := 1.0 / 16.0
	for k := n + 1; p >= 1.0e-17; k++ {
		m := 8.0*float64(k) + float64(j)
		s += p / m
		s -= math.Floor(s)
		p /= 16.0
	}
	return s
}

func main() {
	const hexd = "0123456789abcdef"
	out := make([]byte, 1000)
	for n := int64(0); n < 1000; n++ {
		x := 4.0*series(1, n) - 2.0*series(4, n) - series(5, n) - series(6, n)
		xf := x - math.Floor(x)
		d := int64(math.Floor(16.0 * xf))
		out[n] = hexd[d]
	}
	fmt.Println(string(out))
	fmt.Printf("sha256=%x\n", sha256.Sum256(out))
}
