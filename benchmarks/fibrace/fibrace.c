/* fibrace.c -- Fibonacci checkpoints in C.
 * Walks the recurrence once, capturing fib(8000000),
 * fib(16000000) and fib(24000000) modulo 2^64 (unsigned wrap).
 * Same output as the other versions. */
#include <stdio.h>
#include <stdint.h>

int main(void) {
    uint64_t a = 0, b = 1, m1 = 0, m2 = 0;
    for (long i = 1; i <= 24000000L; i++) {
        uint64_t t = a + b;
        a = b;
        b = t;
        if (i == 8000000L) m1 = a;
        if (i == 16000000L) m2 = a;
    }
    printf("v0=%llu v1=%llu v2=%llu\n", (unsigned long long)m1,
           (unsigned long long)m2, (unsigned long long)a);
    return 0;
}
