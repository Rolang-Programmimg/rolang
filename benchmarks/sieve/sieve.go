// sieve.go -- Sieve of Eratosthenes in Go.
// []bool array + nested marking loops. Prints the prime count,
// sum and largest prime up to 50,000,000.
// Same output as the other versions.
package main

import "fmt"

func main() {
	const n = 50000000
	comp := make([]bool, n+1)
	comp[0] = true
	comp[1] = true
	for p := 2; p*p <= n; p++ {
		if !comp[p] {
			for m := p * p; m <= n; m += p {
				comp[m] = true
			}
		}
	}
	var count int64
	var sum uint64
	largest := 0
	for k := 2; k <= n; k++ {
		if !comp[k] {
			count++
			sum += uint64(k)
			largest = k
		}
	}
	fmt.Printf("count=%d sum=%d largest=%d\n", count, sum, largest)
}
