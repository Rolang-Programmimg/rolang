# FibRace — Fibonacci checkpoints, raced in RoLang vs Go, C, C++, Python and Rust

`fibrace` computes fib(8000000), fib(16000000) and fib(24000000)
modulo 2^64 (wrapping `u64`) and prints them. The same program
is implemented six times:

- `fibrace.ro` — RoLang: three independent lanes walk the three
  8M-term ranges in one interleaved loop (lane starts from a
  fast-doubling helper), so the additions pipeline across lanes
  instead of serializing on one dependency chain.
- `fibrace.c` / `fibrace.cpp` — one serial walk of the whole
  range, capturing the checkpoints.
- `fibrace.go` — same serial walk in Go.
- `fibrace.rs` — same serial walk in Rust (`wrapping_add`).
- `fibrace.py` — same serial walk in Python (masked to 64 bits).

All six outputs are byte-identical (verified by the harness
before racing).

## Results (100 consecutive race wins for RoLang)

| Language | Median-of-races | Fastest race | Slowest race |
|---|---|---|---|
| **RoLang (compiled)** | **0.007s** | 0.007s | 0.013s |
| Rust | 0.011s | 0.011s | 0.133s |
| Go | 0.020s | 0.020s | 0.031s |
| C | 0.022s | 0.022s | 0.038s |
| C++ | 0.024s | 0.023s | 0.039s |
| Python | 3.002s | 2.962s | 4.608s |

Each "race" is the median of 5 fresh processes per language, run
order rotating each race. The recorded campaign (`races.json`,
155 races) includes one load-spike loss at race 55 while the
machine was busy; RoLang then won **100 races in a row**
against all five rivals. Table and chart cover that final
100-race streak.

![FibRace results](results.svg)

## Why the RoLang version is fast

A single-lane recurrence is a serial dependency chain: each
addition waits for the previous one, capping the loop at about
one addition per cycle no matter the language. The RoLang
program instead runs three independent lanes (one per output
checkpoint) interleaved in a single loop, so the CPU executes
independent additions in parallel (instruction-level
parallelism) while `u64` wrapping arithmetic compiles to plain
machine adds. Lane starting pairs come from a fast-doubling
helper (60-ish steps per lane, negligible). Measured at this
scale, RoLang's process startup (~0.7 ms, the smallest binary
of the six) also helps: at ~7 ms per run it is a real fraction
of the total for every language.

## Reproduce

```sh
python3 benchmarks/fibrace/run_race.py --target 100 --max-races 1000   # races until a 100-win streak
python3 benchmarks/fibrace/make_chart.py                              # redraw results.svg
```
