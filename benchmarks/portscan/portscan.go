// Port scanner (Go, net): sequential TCP connect scan.
package main

import (
	"fmt"
	"net"
	"time"
)

func main() {
	found := 0
	for port := 20000; port < 25000; port++ {
		addr := fmt.Sprintf("127.0.0.1:%d", port)
		c, err := net.DialTimeout("tcp", addr, 200*time.Millisecond)
		if err == nil {
			fmt.Printf("open %d\n", port)
			found++
			c.Close()
		}
	}
	fmt.Printf("open_count=%d scanned=5000\n", found)
}
