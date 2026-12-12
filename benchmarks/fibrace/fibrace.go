// fibrace.go -- Fibonacci checkpoints in Go.
// Walks the recurrence once, capturing fib(8000000),
// fib(8000000) and fib(24000000) modulo 2^64 (uint64 wrap).
// Same output as the other versions.
package main

import "fmt"

func main() {
	var a, b, m1, m2 uint64 = 0, 1, 0, 0
	for i := 1; i <= 24000000; i++ {
		t := a + b
		a = b
		b = t
		if i == 8000000 {
			m1 = a
		}
		if i == 16000000 {
			m2 = a
		}
	}
	fmt.Printf("v0=%d v1=%d v2=%d\n", m1, m2, a)
}
