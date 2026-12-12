#!/usr/bin/env python3
# fibrace.py -- Fibonacci checkpoints in Python.
# Walks the recurrence once (mod 2^64), capturing fib(8000000),
# fib(16000000) and fib(24000000). Same output as the others.
MASK = (1 << 64) - 1


def main() -> None:
    a, b, m1, m2 = 0, 1, 0, 0
    for i in range(1, 24000001):
        a, b = b, (a + b) & MASK
        if i == 8000000:
            m1 = a
        elif i == 16000000:
            m2 = a
    print(f"v0={m1} v1={m2} v2={a}")


if __name__ == "__main__":
    main()
