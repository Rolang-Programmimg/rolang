# bench.py -- Python entry in the benchmarks/ speed test (see bench.ro).
# The sieve marks primes with one bytearray slice assignment per prime
# (the idiomatic bulk form); fib and mandel are plain loops.
import sys

sys.setrecursionlimit(10000)


def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


def sieve(n):
    is_prime = bytearray(b"\x01") * (n + 1)
    p = 2
    while p * p <= n:
        if is_prime[p]:
            start = p * p
            count = (n - start) // p + 1
            is_prime[start:n + 1:p] = b"\x00" * count
        p += 1
    count = 0
    total = 0
    for i in range(2, n + 1):
        if is_prime[i]:
            count += 1
            total += i
    return count * 100000000 + total % 100000000


def mandel(w, h, max_iter):
    total = 0
    for y in range(h):
        cy = y * 3.5 / h - 1.75
        for x in range(w):
            cx = x * 3.5 / w - 2.5
            zx = 0.0
            zy = 0.0
            it = 0
            while zx * zx + zy * zy <= 4.0 and it < max_iter:
                nx = zx * zx - zy * zy + cx
                zy = 2.0 * zx * zy + cy
                zx = nx
                it += 1
            total += it
    return total


print(f"fib={fib(32)}")
print(f"sieve={sieve(5000000)}")
print(f"mandel={mandel(600, 600, 200)}")
