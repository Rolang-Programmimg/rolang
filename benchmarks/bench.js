// bench.js -- JavaScript (Node) entry in the benchmarks/ speed test (see bench.ro).
"use strict";

function fib(n) {
    return n < 2 ? n : fib(n - 1) + fib(n - 2);
}

function sieve(n) {
    const isPrime = new Uint8Array(n + 1).fill(1);
    for (let p = 2; p * p <= n; p++) {
        if (isPrime[p]) {
            for (let m = p * p; m <= n; m += p) {
                isPrime[m] = 0;
            }
        }
    }
    let count = 0;
    let sum = 0;
    for (let i = 2; i <= n; i++) {
        if (isPrime[i]) {
            count++;
            sum += i;
        }
    }
    return count * 100000000 + (sum % 100000000);
}

function mandel(w, h, maxIter) {
    let total = 0;
    for (let y = 0; y < h; y++) {
        const cy = y * 3.5 / h - 1.75;
        for (let x = 0; x < w; x++) {
            const cx = x * 3.5 / w - 2.5;
            let zx = 0.0;
            let zy = 0.0;
            let iter = 0;
            while (zx * zx + zy * zy <= 4.0 && iter < maxIter) {
                const nx = zx * zx - zy * zy + cx;
                zy = 2.0 * zx * zy + cy;
                zx = nx;
                iter++;
            }
            total += iter;
        }
    }
    return total;
}

console.log(`fib=${fib(32)}`);
console.log(`sieve=${sieve(5000000)}`);
console.log(`mandel=${mandel(600, 600, 200)}`);
