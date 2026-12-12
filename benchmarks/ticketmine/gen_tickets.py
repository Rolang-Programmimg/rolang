#!/usr/bin/env python3
"""Generate the 1,000,000-line application log for TicketMine.

Each line:
  [<COMPONENT>-<number>] <LEVEL> user=<id> action=<word> ms=<int> msg=<words>

  COMPONENT  one of 12 service names
  LEVEL      INFO (60%) / DEBUG (15%) / WARN (15%) / ERROR (10%)

Deterministic (seed 20261213). Usage: gen_tickets.py <output-path>
"""
import random
import sys

COMPONENTS = [
    "API", "AUTH", "BILL", "CORE", "DB", "EDGE",
    "MAIL", "QUEUE", "SEARCH", "SYNC", "UI", "WORKER",
]
ACTIONS = ["login", "checkout", "fetch", "upload", "delete", "search", "sync", "notify"]
WORDS = [
    "request", "completed", "failed", "timeout", "retry", "queue", "cache",
    "miss", "hit", "slow", "upstream", "db", "lock", "token", "session",
    "payment", "invoice", "delivery", "worker", "job", "batch", "index",
    "query", "connection", "gateway", "auth", "user", "profile", "media",
    "static", "asset", "config", "deploy", "health", "check", "packet",
]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/tickets.log"
    rng = random.Random(20261213)
    out = []
    for _ in range(1_000_000):
        comp = COMPONENTS[rng.randrange(len(COMPONENTS))]
        num = rng.randrange(1000, 10000)
        r = rng.randrange(100)
        if r < 10:
            level = "ERROR"
        elif r < 25:
            level = "WARN"
        elif r < 40:
            level = "DEBUG"
        else:
            level = "INFO"
        user = rng.randrange(1, 1_000_000)
        action = ACTIONS[rng.randrange(len(ACTIONS))]
        ms = rng.randrange(1, 5000)
        msg = " ".join(WORDS[rng.randrange(len(WORDS))] for _ in range(rng.randrange(3, 7)))
        out.append(f"[{comp}-{num}] {level} user={user} action={action} ms={ms} msg={msg}\n")
    with open(path, "w") as f:
        f.writelines(out)
    print(f"wrote {path} 1000000 lines")


if __name__ == "__main__":
    main()
