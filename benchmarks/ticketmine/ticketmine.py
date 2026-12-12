#!/usr/bin/env python3
# ticketmine.py -- ticket-log miner in Python (standard library).
# re field extraction + dict aggregation + hashlib SHA-256.
# Same output as the RoLang/Go/C/C++/Rust versions.
import hashlib
import re
import sys

LINE = re.compile(r"^\[([A-Z]+)-[0-9]+\] (\w+) ")


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/tickets.log"
    agg = {}
    total = 0
    with open(path) as f:
        for raw in f:
            line = raw.rstrip("\n")
            if not line:
                continue
            m = LINE.match(line)
            if not m:
                continue
            comp, level = m.group(1), m.group(2)
            a = agg.get(comp)
            if a is None:
                a = [0, 0, 0, 0, 0, 0]
                agg[comp] = a
            a[0] += 1
            total += 1
            if level == "ERROR":
                a[1] += 1
                a[5] += len(line)
            elif level == "WARN":
                a[2] += 1
            elif level == "INFO":
                a[3] += 1
            elif level == "DEBUG":
                a[4] += 1
    rows = sorted(agg.items(), key=lambda kv: (-kv[1][0], kv[0]))[:10]
    parts = []
    for comp, a in rows:
        parts.append(
            '{"comp":"%s","total":%d,"error":%d,"warn":%d,"info":%d,"debug":%d,"error_bytes":%d}'
            % (comp, a[0], a[1], a[2], a[3], a[4], a[5])
        )
    report = '{"total":%d,"components":[%s]}' % (total, ",".join(parts))
    print(report)
    print("sha256=" + hashlib.sha256(report.encode()).hexdigest())


if __name__ == "__main__":
    main()
