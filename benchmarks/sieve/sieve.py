#!/usr/bin/env python3
# sieve.py -- Sieve of Eratosthenes in Python.
# Odds-only bytearray with slice-assignment marking (the standard
# fast Python sieve). Prints the prime count, sum and largest
# prime up to 50,000,000. Same output as the other versions.


def main() -> None:
    n = 50000000
    size = (n + 1) // 2  # index i represents odd number 2*i+1
    bs = bytearray(b"\x01") * size
    limit = int(n ** 0.5)
    for p in range(3, limit + 1, 2):
        if bs[p // 2]:
            start = (p * p) // 2
            step = p
            bs[start::step] = b"\x00" * ((size - start - 1) // step + 1)
    count = 1  # the prime 2
    total = 2
    largest = 2
    for i in range(1, size):
        if bs[i]:
            v = 2 * i + 1
            count += 1
            total += v
            largest = v
    print(f"count={count} sum={total} largest={largest}")


if __name__ == "__main__":
    main()
