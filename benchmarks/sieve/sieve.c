/* sieve.c -- Sieve of Eratosthenes in C.
 * Byte array + nested marking loops. Prints the prime count,
 * sum and largest prime up to 50,000,000.
 * Same output as the other versions. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

int main(void) {
    const long n = 50000000L;
    unsigned char *comp = malloc((size_t)n + 1);
    if (!comp) return 1;
    memset(comp, 0, (size_t)n + 1);
    comp[0] = comp[1] = 1;
    for (long p = 2; p * p <= n; p++) {
        if (!comp[p]) {
            for (long m = p * p; m <= n; m += p) comp[m] = 1;
        }
    }
    long long count = 0;
    uint64_t sum = 0;
    long largest = 0;
    for (long k = 2; k <= n; k++) {
        if (!comp[k]) {
            count++;
            sum += (uint64_t)k;
            largest = k;
        }
    }
    printf("count=%lld sum=%llu largest=%ld\n", count,
           (unsigned long long)sum, largest);
    free(comp);
    return 0;
}
