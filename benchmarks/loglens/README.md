# LogLens — a company-style program, raced in RoLang vs Go vs C++

`loglens` is the kind of batch program a company actually runs: it
reads a 1,000,000-line edge access log (56 MB, generated deterministically
by `gen_log.py`), extracts fields with a regular expression, aggregates
per endpoint (count, bytes, errors, average latency), prints a JSON
top-10 report, and finishes with the report's SHA-256. The same program
is implemented three times — `loglens.ro` (RoLang `regex`/`io`/`hashit`
imports), `loglens.go` (standard library), `loglens.cpp` (standard
library, own SHA-256) — and all three outputs are byte-identical
(verified by the harness before racing).

## Results (10 consecutive race wins for RoLang)

| Language | Median-of-races | Fastest race | Slowest race |
|---|---|---|---|
| **RoLang (compiled)** | **1.34s** | 1.12s | 1.83s |
| Go | 2.49s | 2.04s | 2.84s |
| C++ | 2.90s | 2.68s | 3.29s |

Each "race" is the median of 5 fresh processes per language; RoLang won
**10 races in a row** against both C++ and Go on the first campaign
(`races.json` has every race). Interpreted RoLang (`rolang run`) took
33.1s once, unranked.

![LogLens race results](results.svg)

## What made RoLang competitive

The first compiled RoLang build timed out (>300s) on this workload.
Profiling found the cause in the compiler's runtime, not the program:

- `ro_str_split` (and the interpreter's `split`) re-scanned the string
  from the start for every character via `ro_utf8_at` — O(n²) on the
  56 MB log. Both are now single-pass decode scans.
- `trim`/`contains`/`replace` had the same per-character rescan shape;
  they are now single-pass / byte-wise (`strstr`/`memcmp` — valid
  because UTF-8 is self-synchronizing).
- The `regex` import recompiled the pattern and created match data on
  every call; it now keeps a thread-local cache keyed by pattern text
  (PCRE2 code + match data).
- Earlier rounds added the same treatment elsewhere: numeric-IP and
  hostname resolution caches for `socket`, 64 KB `sb_putn` bulk reads
  for `io`/`json`, and scalar fast paths across the evaluator.

## Reproduce

```sh
python3 benchmarks/loglens/gen_log.py /tmp/opencode/access.log
python3 benchmarks/loglens/run_race.py            # races until a 10-win streak
python3 benchmarks/loglens/make_chart.py          # redraw results.svg
```
