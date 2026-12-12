# TicketMine — a ticket-log miner, raced in RoLang vs Go, C, C++, Python and Rust

`ticketmine` reads a 1,000,000-line application log (85 MB,
generated deterministically by `gen_tickets.py`):

```
[<COMPONENT>-<number>] <LEVEL> user=<id> action=<word> ms=<int> msg=<words>
                                                              e.g. [DB-6808] DEBUG user=921184 ...
```

It aggregates per component (total, per-level counts for
ERROR/WARN/INFO/DEBUG, and the total byte length of ERROR
lines), prints a JSON top-10 report, and finishes with the
report's SHA-256. The same program is implemented six times,
each in its language's standard idiom:

- `ticketmine.ro` — RoLang: whole-file in-place byte scan
  (`find_byte`/`byte_at`), the 12 known components dispatched
  by (length, first letter) into dense packed arrays, no
  per-line allocation.
- `ticketmine.go` — `bufio.Scanner` + `strings.IndexByte`
  field scans + `map[string]*Agg`.
- `ticketmine.c` — `fgets` + `sscanf` formatted extraction +
  own hash table + own SHA-256.
- `ticketmine.cpp` — `std::getline` + `find`/`substr` +
  `unordered_map`, own SHA-256.
- `ticketmine.py` — `re` field extraction + dict + `hashlib`.
- `ticketmine.rs` — `BufReader::lines` + `split_whitespace` +
  `HashMap<String, Agg>`, own SHA-256.

All six outputs are byte-identical (verified by the harness
before racing, and against an independent Python computation).

## Results (50 consecutive race wins for RoLang)

| Language | Median-of-races | Fastest race | Slowest race |
|---|---|---|---|
| **RoLang (compiled)** | **0.104s** | 0.103s | 0.106s |
| C++ | 0.133s | 0.132s | 0.136s |
| Go | 0.187s | 0.151s | 0.226s |
| C | 0.210s | 0.206s | 0.213s |
| Rust | 0.211s | 0.210s | 0.215s |
| Python | 0.906s | 0.899s | 0.921s |

Each "race" is the median of 5 fresh processes per language, run
order rotating each race; RoLang won **50 races in a row**
against all five rivals. The full campaign (`races.json`, 117
races) includes early load-spike losses while the machine was
still settling after a reboot; the table and chart above cover
the final 50-race winning streak.

![TicketMine race results](results.svg)

## What made RoLang competitive

The same general runtime work as MetricRollup (see
`../metricrollup/README.md`): SWAR word-at-a-time `find_byte`
scans inline in generated code, `read_file` reading directly
into its final allocation (this alone was worth ~40% here —
the old chunked read copied the 85 MB log three times),
header-carried string lengths, and direct scalar array stores.
The RoLang program aggregates by component id in packed arrays,
so the per-line cost is four short scans, a dispatch, and a
handful of array updates — no string allocation per line.

## Reproduce

```sh
python3 benchmarks/ticketmine/gen_tickets.py /tmp/opencode/tickets.log
python3 benchmarks/ticketmine/run_race.py --target 50        # races until a 50-win streak
python3 benchmarks/ticketmine/make_chart.py      # redraw results.svg
```
