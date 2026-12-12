// loglens.go -- edge access-log analyzer in Go (standard library only).
// Reads an access log, extracts fields with regexp, aggregates per
// endpoint, prints a JSON report plus its SHA-256.
package main

import (
	"bufio"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"os"
	"regexp"
	"sort"
	"strconv"
	"strings"
)

type Agg struct {
	count  int64
	bytes  int64
	errors int64
	latSum int64
}

var lineRe = regexp.MustCompile(`^\S+ \S+ (\S+) ([0-9]+) ([0-9]+) ([0-9]+)$`)

func main() {
	path := "/tmp/opencode/access.log"
	if len(os.Args) > 1 {
		path = os.Args[1]
	}
	f, err := os.Open(path)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer f.Close()
	agg := map[string]*Agg{}
	var total, totalErrors int64
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 1024*1024), 1024*1024)
	for sc.Scan() {
		line := sc.Text()
		if line == "" {
			continue
		}
		m := lineRe.FindStringSubmatch(line)
		if m == nil {
			continue
		}
		p := m[1]
		st, _ := strconv.ParseInt(m[2], 10, 64)
		nbytes, _ := strconv.ParseInt(m[3], 10, 64)
		lat, _ := strconv.ParseInt(m[4], 10, 64)
		total++
		a := agg[p]
		if a == nil {
			a = &Agg{}
			agg[p] = a
		}
		a.count++
		a.bytes += nbytes
		a.latSum += lat
		if st >= 400 {
			a.errors++
			totalErrors++
		}
	}
	type kv struct {
		path string
		a    *Agg
	}
	v := make([]kv, 0, len(agg))
	for p, a := range agg {
		v = append(v, kv{p, a})
	}
	sort.Slice(v, func(i, j int) bool {
		if v[i].a.count != v[j].a.count {
			return v[i].a.count > v[j].a.count
		}
		return v[i].path < v[j].path
	})
	var sb strings.Builder
	fmt.Fprintf(&sb, "{\"total\":%d,\"errors\":%d,\"endpoints\":[", total, totalErrors)
	shown := len(v)
	if shown > 10 {
		shown = 10
	}
	for i := 0; i < shown; i++ {
		if i > 0 {
			sb.WriteString(",")
		}
		a := v[i].a
		fmt.Fprintf(&sb, "{\"path\":\"%s\",\"count\":%d,\"bytes\":%d,\"errors\":%d,\"avg_latency\":%d}",
			v[i].path, a.count, a.bytes, a.errors, a.latSum/a.count)
	}
	sb.WriteString("]}")
	report := sb.String()
	sum := sha256.Sum256([]byte(report))
	fmt.Println(report)
	fmt.Printf("sha256=%s\n", hex.EncodeToString(sum[:]))
}
