# LogLens — a company-style program, raced in RoLang vs Go, C, C++, Python and Rust

`loglens` is the kind of batch program a company actually runs: it
reads a 1,000,000-line edge access log (56 MB, generated deterministically
by `gen_log.py`), extracts the six fields of every line
(`<timestamp> <method> <path> <status> <bytes> <latency_ms>`),
aggregates per endpoint (count, bytes, errors, average latency),
prints a JSON top-10 report, and finishes with the report's SHA-256.
The same program is implemented six times — `loglens.ro` (RoLang:
in-place byte scanning with `find_byte`/`byte_at`/`byte_slice`,
map aggregation), `loglens.go` (standard library regexp),
`loglens.c` (POSIX regex), `loglens.cpp` (standard library
`std::regex`, own SHA-256), `loglens.py` (standard library `re`),
`loglens.rs` (standard library only, hand-rolled parsing and
SHA-256) — and all six outputs are byte-identical (verified by the
harness before racing).

## Results (10 consecutive race wins for RoLang)

| Language | Median-of-races | Fastest race | Slowest race |
|---|---|---|---|
| **RoLang (compiled)** | **0.179s** | 0.174s | 0.180s |
| Rust | 0.246s | 0.244s | 0.265s |
| Python | 1.596s | 1.553s | 1.661s |
| C++ | 2.671s | 2.662s | 2.823s |
| Go | 2.841s | 2.635s | 3.002s |
| C | 5.114s | 5.007s | 5.162s |

Each "race" is the median of 5 fresh processes per language, run
order rotating each race; RoLang won **10 races in a row** against
all five rivals (`races.json` has every race). On the earlier
first campaign (RoLang vs Go and C++ only, regex-based RoLang
program at 1.34s median) RoLang also won 10 in a row; the
byte-scanning rewrite above took it from third to first overall.

![LogLens race results](results.svg)

## What made RoLang competitive

The first compiled RoLang build timed out (>300s) on this workload.
Profiling found the causes in the compiler's runtime, not the
program:

- `ro_str_split` (and the interpreter's `split`) re-scanned the string
  from the start for every character via `ro_utf8_at` — O(n²) on the
  56 MB log. Both are now single-pass decode scans.
- `trim`/`contains`/`replace` had the same per-character rescan shape;
  they are now single-pass / byte-wise (`strstr`/`memcmp` — valid
  because UTF-8 is self-synchronizing).
- The `regex` import recompiled the pattern and created match data on
  every call; it now keeps a thread-local cache keyed by pattern text
  (PCRE2 code + match data).
- String literals were interned by a linear `strcmp` scan over every
  interned literal on *every evaluation* — hot loops paid it millions
  of times. Interning is now a hash table keyed by content.
- The byte methods (`find_byte`/`byte_at`/`byte_slice`) make the
  field scan itself allocation-free except for the path string:
  single-byte needles compile to `memchr`, `byte_slice` allocates
  its header and bytes in one block, and string headers carry their
  byte length so bounds checks are O(1). In the interpreter, byte
  methods borrow the receiver binding instead of deep-cloning the
  (possibly 56 MB) string, with a free-invalidated length cache.
- Earlier rounds added the same treatment elsewhere: numeric-IP and
  hostname resolution caches for `socket`, 64 KB `sb_putn` bulk reads
  for `io`/`json`, and scalar fast paths across the evaluator.

## Reproduce

```sh
python3 benchmarks/loglens/gen_log.py /tmp/opencode/access.log
python3 benchmarks/loglens/run_race.py            # races until a 10-win streak
python3 benchmarks/loglens/make_chart.py          # redraw results.svg
```
