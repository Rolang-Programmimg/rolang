#!/usr/bin/env python3
# picalc.py -- Pi hex digits via the BBP formula in Python.
# First 1000 hex digits of pi's fractional part, then SHA-256.
# Same output as the other versions.
import hashlib
import math


def powmod16(exp0, m0):
    result = 1.0
    base = math.fmod(16.0, m0)
    e = exp0
    while e > 0:
        if e % 2 == 1:
            result = math.fmod(result * base, m0)
        base = math.fmod(base * base, m0)
        e //= 2
    return result


def series(j, n):
    s = 0.0
    for k in range(n + 1):
        m = 8.0 * k + j
        s += powmod16(n - k, m) / m
        s -= math.floor(s)
    p = 1.0 / 16.0
    k = n + 1
    while p >= 1.0e-17:
        m = 8.0 * k + j
        s += p / m
        s -= math.floor(s)
        p /= 16.0
        k += 1
    return s


def main() -> None:
    hexd = "0123456789abcdef"
    out = []
    for n in range(1000):
        x = 4.0 * series(1, n) - 2.0 * series(4, n) - series(5, n) - series(6, n)
        xf = x - math.floor(x)
        d = int(math.floor(16.0 * xf))
        out.append(hexd[d])
    text = "".join(out)
    print(text)
    print("sha256=" + hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
