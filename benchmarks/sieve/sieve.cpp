// sieve.cpp -- Sieve of Eratosthenes in C++.
// vector<char> byte array + nested marking loops. Prints the
// prime count, sum and largest prime up to 50,000,000.
// Same output as the other versions.
#include <cstdio>
#include <cstdint>
#include <vector>

int main() {
    const long n = 50000000L;
    std::vector<char> comp((size_t)n + 1, 0);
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
    return 0;
}
