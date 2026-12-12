// ticketmine.go -- ticket-log miner in Go (standard library only).
// bufio.Scanner + strings.IndexByte field scans + map aggregation.
// Same output as the RoLang/C/C++/Python/Rust versions.
package main

import (
	"bufio"
	"crypto/sha256"
	"fmt"
	"os"
	"sort"
	"strings"
)

type Agg struct {
	total       int64
	errCount    int64
	warnCount   int64
	infoCount   int64
	debugCount  int64
	errorBytes  int64
}

func main() {
	path := "/tmp/opencode/tickets.log"
	if len(os.Args) > 1 {
		path = os.Args[1]
	}
	f, err := os.Open(path)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer f.Close()
	agg := make(map[string]*Agg)
	var total int64
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 64*1024), 1024*1024)
	for sc.Scan() {
		line := sc.Text()
		if len(line) < 4 || line[0] != '[' {
			continue
		}
		dash := strings.IndexByte(line, '-')
		if dash <= 1 {
			continue
		}
		rb := strings.IndexByte(line[dash+1:], ']')
		if rb < 0 {
			continue
		}
		rb += dash + 1
		if rb+2 >= len(line) {
			continue
		}
		rest := line[rb+2:]
		sp := strings.IndexByte(rest, ' ')
		if sp <= 0 {
			continue
		}
		comp := line[1:dash]
		level := rest[:sp]
		a, ok := agg[comp]
		if !ok {
			a = &Agg{}
			agg[comp] = a
		}
		a.total++
		total++
		switch level {
		case "ERROR":
			a.errCount++
			a.errorBytes += int64(len(line))
		case "WARN":
			a.warnCount++
		case "INFO":
			a.infoCount++
		case "DEBUG":
			a.debugCount++
		}
	}
	type row struct {
		key string
		a   *Agg
	}
	rows := make([]row, 0, len(agg))
	for k, a := range agg {
		rows = append(rows, row{k, a})
	}
	sort.Slice(rows, func(i, j int) bool {
		if rows[i].a.total != rows[j].a.total {
			return rows[i].a.total > rows[j].a.total
		}
		return rows[i].key < rows[j].key
	})
	var b strings.Builder
	fmt.Fprintf(&b, "{\"total\":%d,\"components\":[", total)
	for i, r := range rows {
		if i >= 10 {
			break
		}
		if i > 0 {
			b.WriteByte(',')
		}
		fmt.Fprintf(&b, "{\"comp\":\"%s\",\"total\":%d,\"error\":%d,\"warn\":%d,\"info\":%d,\"debug\":%d,\"error_bytes\":%d}",
			r.key, r.a.total, r.a.errCount, r.a.warnCount, r.a.infoCount, r.a.debugCount, r.a.errorBytes)
	}
	b.WriteString("]}")
	report := b.String()
	fmt.Println(report)
	fmt.Printf("sha256=%x\n", sha256.Sum256([]byte(report)))
}
