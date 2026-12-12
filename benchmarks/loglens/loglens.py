#!/usr/bin/env python3
# loglens.py -- edge access-log analyzer in Python (standard library).
# Reads an access log, extracts fields with re, aggregates per
# endpoint, prints a JSON report plus its SHA-256.
import hashlib
import re
import sys

LINE = re.compile(r"^\S+ \S+ (\S+) ([0-9]+) ([0-9]+) ([0-9]+)$")


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/access.log"
    agg = {}
    total = 0
    total_errors = 0
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            m = LINE.match(line)
            if not m:
                continue
            p, st, nbytes, lat = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
            total += 1
            a = agg.get(p)
            if a is None:
                a = [0, 0, 0, 0]
                agg[p] = a
            a[0] += 1
            a[1] += nbytes
            a[3] += lat
            if st >= 400:
                a[2] += 1
                total_errors += 1
    items = sorted(agg.items(), key=lambda kv: (-kv[1][0], kv[0]))[:10]
    parts = []
    for p, a in items:
        parts.append(
            '{"path":"%s","count":%d,"bytes":%d,"errors":%d,"avg_latency":%d}'
            % (p, a[0], a[1], a[2], a[3] // a[0] if a[0] else 0)
        )
    report = '{"total":%d,"errors":%d,"endpoints":[%s]}' % (total, total_errors, ",".join(parts))
    print(report)
    print("sha256=" + hashlib.sha256(report.encode()).hexdigest())


if __name__ == "__main__":
    main()
