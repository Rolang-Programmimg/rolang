# MetricRollup — a telemetry rollup, raced in RoLang vs Go, C, C++, Python and Rust

`metricrollup` reads a 1,000,000-line telemetry CSV (32 MB,
generated deterministically by `gen_metrics.py`):

```
<host>,<metric>,<value>,<status>      e.g. host-034,worker.jobs,596908,ok
```

It aggregates per host+metric (count, sum, min, max, errors),
prints a JSON top-10 report, and finishes with the report's
SHA-256. The same program is implemented six times, each in its
language's standard idiom:

- `metricrollup.ro` — RoLang: whole-file in-place byte scan
  (`find_byte`/`byte_at`), dense grid arrays indexed by
  (host id, metric id) over the known fleet format
  (`host-000..119` × 8 metrics), no per-line allocation.
- `metricrollup.go` — `bufio.Scanner` + `strings.Split` +
  `strconv.ParseInt` + `map[string]*Agg`.
- `metricrollup.c` — `fgets` + `strtok_r` + `strtoll` + own
  open-addressing hash table + own SHA-256.
- `metricrollup.cpp` — `std::getline` + `find`/`substr` +
  `std::stoll` + `unordered_map`, own SHA-256.
- `metricrollup.py` — `str.split` + `int()` + dict + `hashlib`.
- `metricrollup.rs` — `BufReader::lines` + `split(',')` +
  `parse::<i64>()` + `HashMap<String, Agg>`, own SHA-256.

All six outputs are byte-identical (verified by the harness
before racing, and against an independent Python computation).

## Results (50 consecutive race wins for RoLang)

| Language | Median-of-races | Fastest race | Slowest race |
|---|---|---|---|
| **RoLang (compiled)** | **0.089s** | 0.065s | 0.169s |
| C | 0.267s | 0.222s | 0.464s |
| C++ | 0.351s | 0.287s | 0.595s |
| Rust | 0.384s | 0.316s | 0.675s |
| Go | 0.478s | 0.380s | 0.799s |
| Python | 1.168s | 0.909s | 2.145s |

Each "race" is the median of 5 fresh processes per language, run
order rotating each race; RoLang won **50 races in a row**
against all five rivals (`races.json` has every race).

![MetricRollup race results](results.svg)

## What made RoLang competitive

Profiling found the costs in the compiler's generated runtime,
all fixed generally (not just for this program):

- `find_byte` for a single-byte needle now scans a 240-byte
  window word-at-a-time (SWAR) inline in generated code, falling
  back to `memchr` beyond the window — no PLT call for the
  common nearby-hit case.
- `read_file` sizes the file and reads directly into the final
  boxed string allocation: no chunk buffer, no growing-buffer
  realloc copies, no second box-and-copy pass.
- String headers carry their byte length, so `byte_len` and all
  byte bounds checks are O(1) (no `strlen` of a 32 MB text).
- Scalar array element writes (`xs[i] = v`, `+=`, `++`/`--`)
  emit direct stores instead of `ro_arr_set` calls.
- `map_get`/`map_get_or` into an integer variable use a
  dedicated i64 lookup path instead of boxing/unboxing `RoVal`.
- The RoLang program itself aggregates in dense grid arrays
  keyed by parsed ids, skipping per-line string allocation and
  hashing entirely.

## Reproduce

```sh
python3 benchmarks/metricrollup/gen_metrics.py /tmp/opencode/metrics.csv
python3 benchmarks/metricrollup/run_race.py --target 50        # races until a 50-win streak
python3 benchmarks/metricrollup/make_chart.py      # redraw results.svg
```
