/* mandelbrot.c -- Mandelbrot escape-time checksum in C.
 * 400x400 grid over [-2,1] x [-1.5,1.5], max 200 iterations.
 * Same output as the other versions. */
#include <stdio.h>
#include <stdint.h>

int main(void) {
    const long w = 400, h = 400, max_iter = 200;
    uint64_t total_iters = 0;
    long escaped = 0;
    for (long py = 0; py < h; py++) {
        double y = -1.5 + 3.0 * py / 399.0;
        for (long px = 0; px < w; px++) {
            double x = -2.0 + 3.0 * px / 399.0;
            double zx = 0.0, zy = 0.0;
            long iter = 0;
            while (iter < max_iter && zx * zx + zy * zy <= 4.0) {
                double nx = zx * zx - zy * zy + x;
                zy = 2.0 * zx * zy + y;
                zx = nx;
                iter++;
            }
            total_iters += (uint64_t)iter;
            if (iter < max_iter) escaped++;
        }
    }
    printf("iters=%llu escaped=%ld\n", (unsigned long long)total_iters, escaped);
    return 0;
}
