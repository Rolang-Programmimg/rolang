#!/usr/bin/env python3
"""LogLens race: RoLang vs Go vs C++ on the same 1M-line access log.

Each language's program (same directory) regex-parses every line,
aggregates per endpoint, and prints a JSON report + SHA-256.
A "race" times 5 fresh processes per language (median). RoLang
must beat BOTH C++ and Go by median to win a race; we race until
10 consecutive wins or 40 races, and record every race.

Usage: python3 run_race.py [--reps N] [--target N] [--max-races N]
Env: LOGLENS_LOG overrides the log path (default /tmp/opencode/access.log).
"""
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROLANG = os.path.join(ROOT, "rolang")
LOG = os.environ.get("LOGLENS_LOG", "/tmp/opencode/access.log")


def build_all(work):
    def run(cmd):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"build failed: {cmd}\n{r.stdout}\n{r.stderr}")

    run([ROLANG, "compile", os.path.join(HERE, "loglens.ro"), "-O2",
         "-o", os.path.join(work, "loglens_ro")])
    run(["g++", "-O3", "-o", os.path.join(work, "loglens_cpp"),
         os.path.join(HERE, "loglens.cpp")])
    run(["go", "build", "-o", os.path.join(work, "loglens_go"),
         os.path.join(HERE, "loglens.go")])
    return {
        "RoLang": [os.path.join(work, "loglens_ro")],
        "C++": [os.path.join(work, "loglens_cpp")],
        "Go": [os.path.join(work, "loglens_go")],
    }


def timed(cmd, reps):
    samples = []
    out = None
    for _ in range(reps):
        t0 = time.perf_counter()
        r = subprocess.run(cmd + [LOG], capture_output=True, text=True, timeout=600)
        samples.append(time.perf_counter() - t0)
        if r.returncode != 0:
            raise RuntimeError(f"{cmd} exited {r.returncode}: {r.stderr[:300]}")
        out = r.stdout
    return statistics.median(samples), out


def main():
    reps = 5
    target = 10
    max_races = 40
    if "--reps" in sys.argv:
        reps = int(sys.argv[sys.argv.index("--reps") + 1])
    if "--target" in sys.argv:
        target = int(sys.argv[sys.argv.index("--target") + 1])
    if "--max-races" in sys.argv:
        max_races = int(sys.argv[sys.argv.index("--max-races") + 1])
    with tempfile.TemporaryDirectory(prefix="loglens_") as work:
        cmds = build_all(work)
        # Output parity check (all three byte-identical).
        outs = {}
        for name, cmd in cmds.items():
            r = subprocess.run(cmd + [LOG], capture_output=True, text=True, timeout=600)
            outs[name] = r.stdout
        names = list(outs)
        assert all(outs[n] == outs[names[0]] for n in names), "output mismatch!\n" + "\n".join(
            f"--- {n} ---\n{outs[n][:400]}" for n in names)
        print(f"output parity OK ({names[0]} == C++ == Go, {len(outs[names[0]])} bytes)", flush=True)

        races = []
        streak = 0
        best_streak = 0
        for race in range(1, max_races + 1):
            med = {}
            for name in ("RoLang", "C++", "Go"):
                med[name], _ = timed(cmds[name], reps)
            win = med["RoLang"] < med["C++"] and med["RoLang"] < med["Go"]
            streak = streak + 1 if win else 0
            best_streak = max(best_streak, streak)
            rec = {"race": race, "RoLang": med["RoLang"], "C++": med["C++"], "Go": med["Go"],
                   "win": win, "streak": streak}
            races.append(rec)
            print(f"race {race:2}: RoLang {med['RoLang']:.3f}s  C++ {med['C++']:.3f}s  Go {med['Go']:.3f}s  "
                  f"{'WIN' if win else 'lose'} (streak {streak})", flush=True)
            if streak >= target:
                break
        summary = {
            "log": LOG,
            "reps_per_race": reps,
            "races": races,
            "final_streak": streak,
            "best_streak": best_streak,
            "target": target,
        }
        with open(os.path.join(HERE, "races.json"), "w") as f:
            json.dump(summary, f, indent=1)
        print(f"\ndone: best streak {best_streak}, final streak {streak} after {len(races)} races "
              f"(results in races.json)")
        return 0 if streak >= target else 1


if __name__ == "__main__":
    sys.exit(main())
