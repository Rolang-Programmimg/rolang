#!/usr/bin/env python3
"""Test every RoLang import/mod through RoStudio with small projects.

For each area (17 imports + 5 mods, via tests/run_ten_each.py cases):
  * write the case source as a small project (main.ro + rolang.toml)
  * rostudio format <file>          (in place, via the IDE)
  * rostudio check --json <file>    (expect ok:true, no diagnostics)
  * rostudio run --json <file>      (expect ok:true, exitCode 0)
  * direct `rolang run`             (stdout must match the IDE run)
GUI is headless, AI simulated, wifi/blues run against fake nmcli /
bluetoothctl stubs on PATH (the wireless log must show real calls).
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("ROSTUDIO_PROJECTS_DIR", "/tmp/rolang-rostudio-projects")
RS = shutil.which("rostudio") or os.path.expanduser("~/.local/bin/rostudio")
RL = shutil.which("rolang") or os.path.join(ROOT, "rolang")

spec = importlib.util.spec_from_file_location("ten", os.path.join(ROOT, "tests/run_ten_each.py"))
ten = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ten)

AREAS = ["quickprt", "errors", "io", "linux", "CLI", "GUI", "socket",
         "filesys", "ai", "sql", "systemproc", "hashit", "json",
         "concurrency", "time", "wifi", "blues",
         "esp32", "arduino", "raspberrypi", "code", "flipper"]

def pick(area):
    for c in ten.CASES:
        if c["area"] != area:
            continue
        if area == "CLI" and c["name"] == "flag-on":
            return c
        if c.get("args") or c.get("stdin"):
            continue
        if c.get("tool") and not shutil.which(c["tool"]):
            continue
        return c
    return None

def make_env(case, tmp):
    env = dict(os.environ)
    env["ROLANG_GUI_HEADLESS"] = "1"
    env["ROLANG_AI_SIM"] = "1"
    env["QT_QPA_PLATFORM"] = "offscreen"
    if case.get("fake_wireless"):
        fakebin = os.path.join(tmp, "fakebin")
        os.makedirs(fakebin, exist_ok=True)
        for toolname in ("nmcli", "bluetoothctl"):
            stub = os.path.join(fakebin, toolname)
            with open(stub, "w") as f:
                f.write('#!/bin/sh\necho "' + toolname + ':$*" >> "$WIRELESS_LOG"\nexit 0\n')
            os.chmod(stub, 0o755)
        env["WIRELESS_LOG"] = os.path.join(tmp, "wireless.log")
        open(env["WIRELESS_LOG"], "w").close()
        env["PATH"] = fakebin + os.pathsep + env.get("PATH", "")
    return env

def run_json(cmd, env, cwd):
    p = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=cwd, timeout=120)
    try:
        return p.returncode, json.loads(p.stdout)
    except Exception:
        return p.returncode, {"_raw": p.stdout, "_stderr": p.stderr}

def main():
    only = sys.argv[1:] or AREAS
    shutil.rmtree(BASE, ignore_errors=True)
    results = []
    for idx, area in enumerate(only):
        case = pick(area)
        if case is None:
            results.append((area, "SKIP", "no suitable case"))
            print(f"SKIP {area:14} no suitable case", flush=True)
            continue
        src = case["src"].replace("__PORT__", str(24100 + idx * 17))
        proj = os.path.join(BASE, area)
        os.makedirs(proj)
        main_ro = os.path.join(proj, "main.ro")
        with open(main_ro, "w") as f:
            f.write(src)
        with open(os.path.join(proj, "rolang.toml"), "w") as f:
            f.write(f'name = "rostudio-{area}"\nentry = "main.ro"\n')
        env = make_env(case, proj)
        problems = []
        # format via the IDE (in place)
        subprocess.run([RS, "format", main_ro], capture_output=True, text=True, env=env, timeout=60)
        rc, chk = run_json([RS, "check", "--json", main_ro], env, proj)
        if not chk.get("ok") or chk.get("diagnostics"):
            problems.append(f"check rc={rc} {chk}")
        run_cmd = [RS, "run", "--json", main_ro]
        if case.get("args"):
            run_cmd += ["--"] + case["args"]
        rc, ran = run_json(run_cmd, env, proj)
        if not ran.get("ok") or ran.get("exitCode") != 0:
            problems.append(f"run rc={rc} {ran}")
        # direct rolang run must produce identical stdout
        direct = subprocess.run([RL, "run", main_ro] + (case.get("args") or []), capture_output=True, text=True,
                                env=env, cwd=proj, timeout=120)
        if ran.get("stdout") != direct.stdout or direct.returncode != 0:
            problems.append(f"parity: ide={ran.get('stdout')!r} direct rc={direct.returncode} out={direct.stdout!r} err={direct.stderr[:200]!r}")
        wireless = ""
        if case.get("fake_wireless"):
            with open(env["WIRELESS_LOG"]) as f:
                wireless = f.read().strip().replace("\n", " | ")
            if not wireless:
                problems.append("wireless log empty (no tool calls)")
        first_line = (ran.get("stdout") or "").strip().splitlines()
        note = first_line[0][:70] if first_line else "(no stdout)"
        if wireless:
            note += f"  [tools: {wireless[:90]}...]"
        results.append((area, "PASS" if not problems else "FAIL", note if not problems else "; ".join(problems)[:300]))
        print(f"{results[-1][1]:4} {area:14} {results[-1][2]}", flush=True)
    passed = sum(1 for _, s, _ in results if s == "PASS")
    print(f"\nRoStudio small-project tests: {passed}/{len(results)} passed (projects in {BASE})")
    return 0 if passed == len(results) else 1

if __name__ == "__main__":
    sys.exit(main())
