#!/usr/bin/env python3
"""Port-scan speed test: the same sequential TCP scanner in 9 languages.

Each scanner (portscan.* in this directory) connect-scans
127.0.0.1:20000..24999 (5000 ports, 200ms timeout) using only its own
socket library -- RoLang uses its `socket` import `probe as ok;`.
The harness opens listeners on 8 known ports, verifies every scanner
prints the identical result, and times 5 fresh processes (median).

Usage: python3 run_portscan.py [--reps N]
"""
import os
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROLANG = os.path.join(ROOT, "rolang")
OPEN_PORTS = [20000, 20007, 20123, 21000, 22222, 23001, 24009, 24999]
EXPECTED = "".join(f"open {p}\n" for p in OPEN_PORTS) + "open_count=8 scanned=5000\n"

LISTENER = r"""
import socket, time
socks = []
for p in [20000, 20007, 20123, 21000, 22222, 23001, 24009, 24999]:
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", p))
    s.listen(128)
    socks.append(s)
print("ready", flush=True)
time.sleep(3600)
"""


def build_all(work):
    cmds = {}
    def run(cmd, **kw):
        r = subprocess.run(cmd, capture_output=True, text=True, **kw)
        if r.returncode != 0:
            raise RuntimeError(f"build failed: {cmd}\n{r.stdout}\n{r.stderr}")
        return r

    run([ROLANG, "compile", os.path.join(HERE, "portscan.ro"), "-O3",
         "-o", os.path.join(work, "scan_rolang")])
    run(["cc", "-O3", os.path.join(HERE, "portscan.c"), "-o", os.path.join(work, "scan_c")])
    run(["c++", "-O3", os.path.join(HERE, "portscan.cpp"), "-o", os.path.join(work, "scan_cpp")])
    run(["rustc", "-C", "opt-level=3", os.path.join(HERE, "portscan.rs"), "-o", os.path.join(work, "scan_rust")])
    run(["go", "build", "-o", os.path.join(work, "scan_go"), os.path.join(HERE, "portscan.go")])
    run(["dotnet", "build", os.path.join(HERE, "csharp", "portscan.csproj"),
         "-c", "Release", "-o", os.path.join(work, "csharp_out"), "--nologo", "-v", "q"])
    run(["javac", "-d", work, os.path.join(HERE, "Portscan.java")])

    cmds["RoLang (compiled)"] = [os.path.join(work, "scan_rolang")]
    cmds["C"] = [os.path.join(work, "scan_c")]
    cmds["C++"] = [os.path.join(work, "scan_cpp")]
    cmds["Rust"] = [os.path.join(work, "scan_rust")]
    cmds["Go"] = [os.path.join(work, "scan_go")]
    cmds["C#"] = ["dotnet", os.path.join(work, "csharp_out", "portscan.dll")]
    cmds["JavaScript"] = ["node", os.path.join(HERE, "portscan.js")]
    cmds["Java"] = ["java", "-cp", work, "Portscan"]
    cmds["Python"] = [sys.executable, os.path.join(HERE, "portscan.py")]
    return cmds


def timed(cmd, reps):
    samples = []
    out = None
    for _ in range(reps):
        t0 = time.perf_counter()
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        samples.append(time.perf_counter() - t0)
        if r.returncode != 0:
            raise RuntimeError(f"{cmd} exited {r.returncode}: {r.stderr[:300]}")
        out = r.stdout
    return statistics.median(samples) * 1000.0, out


def main():
    reps = 5
    if "--reps" in sys.argv:
        reps = int(sys.argv[sys.argv.index("--reps") + 1])
    listener = subprocess.Popen([sys.executable, "-c", LISTENER],
                                stdout=subprocess.PIPE, text=True)
    listener.stdout.readline()
    try:
        with tempfile.TemporaryDirectory(prefix="portscan_") as work:
            cmds = build_all(work)
            results = []
            for name, cmd in cmds.items():
                ms, out = timed(cmd, reps)
                ok = out == EXPECTED
                results.append((name, ms, ok))
                print(f"{name:18} {ms:9.1f} ms  output={'OK' if ok else 'MISMATCH'}", flush=True)
                if not ok:
                    print("--- got ---\n" + out + "--- expected ---\n" + EXPECTED, flush=True)
            # RoLang interpreted, unranked (single run).
            t0 = time.perf_counter()
            r = subprocess.run([ROLANG, "run", os.path.join(HERE, "portscan.ro")],
                               capture_output=True, text=True, timeout=900)
            interp_ms = (time.perf_counter() - t0) * 1000.0
            print(f"{'RoLang (interp)':18} {interp_ms:9.1f} ms  output={'OK' if r.stdout == EXPECTED else 'MISMATCH'} (unranked)", flush=True)
            print("\nRanked (compiled/native entries, median of %d):" % reps)
            for i, (name, ms, ok) in enumerate(sorted(results, key=lambda x: x[1]), 1):
                print(f"  {i}. {name:18} {ms:.1f} ms")
            bad = [n for n, _, ok in results if not ok]
            return 1 if bad else 0
    finally:
        listener.kill()


if __name__ == "__main__":
    sys.exit(main())
