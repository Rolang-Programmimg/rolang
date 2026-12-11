// bench.go -- Go entry in the benchmarks/ speed test (see bench.ro).
package main

import "fmt"

func fib(n int64) int64 {
	if n < 2 {
		return n
	}
	return fib(n-1) + fib(n-2)
}

func sieve(n int64) int64 {
	isPrime := make([]bool, n+1)
	for i := range isPrime {
		isPrime[i] = true
	}
	for p := int64(2); p*p <= n; p++ {
		if isPrime[p] {
			for m := p * p; m <= n; m += p {
				isPrime[m] = false
			}
		}
	}
	var count, sum int64
	for i := int64(2); i <= n; i++ {
		if isPrime[i] {
			count++
			sum += i
		}
	}
	return count*100000000 + sum%100000000
}

func mandel(w, h, maxIter int64) int64 {
	var total int64
	for y := int64(0); y < h; y++ {
		for x := int64(0); x < w; x++ {
			cx := float64(x)*3.5/float64(w) - 2.5
			cy := float64(y)*3.5/float64(h) - 1.75
			var zx, zy float64
			var iter int64
			for zx*zx+zy*zy <= 4.0 && iter < maxIter {
				nx := zx*zx - zy*zy + cx
				zy = 2.0*zx*zy + cy
				zx = nx
				iter++
			}
			total += iter
		}
	}
	return total
}

func main() {
	fmt.Printf("fib=%d\n", fib(32))
	fmt.Printf("sieve=%d\n", sieve(5000000))
	fmt.Printf("mandel=%d\n", mandel(600, 600, 200))
}
