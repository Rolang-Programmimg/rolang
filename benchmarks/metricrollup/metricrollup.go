// metricrollup.go -- telemetry rollup in Go (standard library only).
// bufio.Scanner + strings.Split + strconv.ParseInt + map aggregation.
// Same output as the RoLang/C/C++/Python/Rust versions.
package main

import (
	"bufio"
	"crypto/sha256"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

type Agg struct {
	count  int64
	sum    int64
	min    int64
	max    int64
	errors int64
}

func main() {
	path := "/tmp/opencode/metrics.csv"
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
	var total, totalErrs int64
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 64*1024), 1024*1024)
	for sc.Scan() {
		line := sc.Text()
		if line == "" {
			continue
		}
		parts := strings.Split(line, ",")
		if len(parts) != 4 || parts[0] == "" || parts[1] == "" || parts[2] == "" || parts[3] == "" {
			continue
		}
		value, err := strconv.ParseInt(parts[2], 10, 64)
		if err != nil {
			continue
		}
		key := parts[0] + "," + parts[1]
		a, ok := agg[key]
		if !ok {
			a = &Agg{min: value, max: value}
			agg[key] = a
		}
		a.count++
		a.sum += value
		if value < a.min {
			a.min = value
		}
		if value > a.max {
			a.max = value
		}
		total++
		if parts[3] == "err" {
			a.errors++
			totalErrs++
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
		if rows[i].a.count != rows[j].a.count {
			return rows[i].a.count > rows[j].a.count
		}
		return rows[i].key < rows[j].key
	})
	var b strings.Builder
	fmt.Fprintf(&b, "{\"total\":%d,\"errors\":%d,\"rows\":[", total, totalErrs)
	for i, r := range rows {
		if i >= 10 {
			break
		}
		if i > 0 {
			b.WriteByte(',')
		}
		fmt.Fprintf(&b, "{\"key\":\"%s\",\"count\":%d,\"sum\":%d,\"min\":%d,\"max\":%d,\"errors\":%d,\"avg\":%d}",
			r.key, r.a.count, r.a.sum, r.a.min, r.a.max, r.a.errors, r.a.sum/r.a.count)
	}
	b.WriteString("]}")
	report := b.String()
	fmt.Println(report)
	fmt.Printf("sha256=%x\n", sha256.Sum256([]byte(report)))
}
