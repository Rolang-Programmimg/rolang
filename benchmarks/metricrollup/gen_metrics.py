#!/usr/bin/env python3
"""Generate the 1,000,000-line telemetry CSV for MetricRollup.

Each line: <host>,<metric>,<value>,<status>
  host    host-000 .. host-119
  metric  one of 8 metric names
  value   integer 1 .. 2,000,000
  status  ok (90%) / warn (7%) / err (3%)

Deterministic (seed 20261212). Usage: gen_metrics.py <output-path>
"""
import random
import sys

METRICS = [
    "api.latency", "api.requests", "db.query_ms", "cache.hit_ms",
    "worker.jobs", "net.recv_kb", "net.send_kb", "auth.logins",
]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/metrics.csv"
    rng = random.Random(20261212)
    out = []
    for _ in range(1_000_000):
        host = f"host-{rng.randrange(120):03d}"
        metric = METRICS[rng.randrange(len(METRICS))]
        value = rng.randrange(1, 2_000_001)
        r = rng.randrange(100)
        status = "err" if r < 3 else ("warn" if r < 10 else "ok")
        out.append(f"{host},{metric},{value},{status}\n")
    with open(path, "w") as f:
        f.writelines(out)
    print(f"wrote {path} 1000000 lines")


if __name__ == "__main__":
    main()
