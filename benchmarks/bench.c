/* bench.c -- C entry in the benchmarks/ speed test (see bench.ro). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long long fib(long long n) {
    return n < 2 ? n : fib(n - 1) + fib(n - 2);
}

static long long sieve(long long n) {
    char *is_prime = malloc((size_t)n + 1);
    memset(is_prime, 1, (size_t)n + 1);
    for (long long p = 2; p * p <= n; p++) {
        if (is_prime[p]) {
            for (long long m = p * p; m <= n; m += p) {
                is_prime[m] = 0;
            }
        }
    }
    long long count = 0, sum = 0;
    for (long long i = 2; i <= n; i++) {
        if (is_prime[i]) {
            count++;
            sum += i;
        }
    }
    free(is_prime);
    return count * 100000000LL + sum % 100000000LL;
}

static long long mandel(long long w, long long h, long long max_iter) {
    long long total = 0;
    for (long long y = 0; y < h; y++) {
        for (long long x = 0; x < w; x++) {
            double cx = (double)x * 3.5 / (double)w - 2.5;
            double cy = (double)y * 3.5 / (double)h - 1.75;
            double zx = 0.0, zy = 0.0;
            long long iter = 0;
            while (zx * zx + zy * zy <= 4.0 && iter < max_iter) {
                double nx = zx * zx - zy * zy + cx;
                zy = 2.0 * zx * zy + cy;
                zx = nx;
                iter++;
            }
            total += iter;
        }
    }
    return total;
}

int main(void) {
    printf("fib=%lld\n", fib(32));
    printf("sieve=%lld\n", sieve(5000000));
    printf("mandel=%lld\n", mandel(600, 600, 200));
    return 0;
}
