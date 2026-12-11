# Port-scan speed test

The same sequential TCP port scanner written in nine languages, each
using only that language's socket library — RoLang uses its `socket`
import (`set_client` + `probe as ok;`, SPEC §10.8). Every scanner
connect-scans `127.0.0.1:20000..24999` (5000 ports, 200 ms timeout)
and prints `open <port>` per hit plus a final count. The harness
(`run_portscan.py`) holds 8 listeners open on known ports, verifies
all nine outputs are byte-identical, and times 5 fresh processes
(median). RoLang-compiled is ranked; RoLang-interpreted is a single
unranked run.

## Latest results

| # | Language | Median (5 runs) | Output |
|---|----------|-----------------|--------|
| 1 | C | 107.7 ms | OK |
| 2 | Rust | 112.1 ms | OK |
| 3 | C++ | 115.5 ms | OK |
| 4 | **RoLang (compiled)** | **124.5 ms** | OK |
| 5 | Go | 245.3 ms | OK |
| 6 | Python | 350.9 ms | OK |
| 7 | Java | 750.3 ms | OK |
| 8 | JavaScript (Node) | 771.1 ms | OK |
| 9 | C# | 1475.7 ms | OK |
| — | RoLang (interpreted, unranked) | 206.2 ms | OK |

All outputs identical (`open_count=8 scanned=5000` over the same 8
ports). A localhost connect-scan is dominated by syscalls and process
startup, so the interpreted RoLang number lands close to its compiled
one; the managed/JIT entries pay their cold-start cost. Reproduce:

```sh
python3 benchmarks/portscan/run_portscan.py
```
