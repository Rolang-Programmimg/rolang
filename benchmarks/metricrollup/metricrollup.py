#!/usr/bin/env python3
# metricrollup.py -- telemetry rollup in Python (standard library).
# Splits each CSV line, aggregates per host+metric, prints a JSON
# top-10 report plus its SHA-256. Same output as the other versions.
import hashlib
import sys


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/metrics.csv"
    agg = {}
    total = 0
    total_errs = 0
    with open(path) as f:
        for raw in f:
            line = raw.rstrip("\n")
            if not line:
                continue
            parts = line.split(",")
            if len(parts) != 4:
                continue
            host, metric, vtext, status = parts
            if not host or not metric or not vtext or not status:
                continue
            if not vtext.isdigit():
                continue
            value = int(vtext)
            key = host + "," + metric
            a = agg.get(key)
            if a is None:
                a = [0, 0, value, value, 0]
                agg[key] = a
            a[0] += 1
            a[1] += value
            if value < a[2]:
                a[2] = value
            if value > a[3]:
                a[3] = value
            total += 1
            if status == "err":
                a[4] += 1
                total_errs += 1
    rows = sorted(agg.items(), key=lambda kv: (-kv[1][0], kv[0]))[:10]
    parts = []
    for key, a in rows:
        parts.append(
            '{"key":"%s","count":%d,"sum":%d,"min":%d,"max":%d,"errors":%d,"avg":%d}'
            % (key, a[0], a[1], a[2], a[3], a[4], a[1] // a[0])
        )
    report = '{"total":%d,"errors":%d,"rows":[%s]}' % (total, total_errs, ",".join(parts))
    print(report)
    print("sha256=" + hashlib.sha256(report.encode()).hexdigest())


if __name__ == "__main__":
    main()
