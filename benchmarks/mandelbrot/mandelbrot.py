#!/usr/bin/env python3
# mandelbrot.py -- Mandelbrot escape-time checksum in Python.
# 400x400 grid over [-2,1] x [-1.5,1.5], max 200 iterations.
# Same output as the other versions.


def main() -> None:
    w, h, max_iter = 400, 400, 200
    total_iters = 0
    escaped = 0
    for py in range(h):
        y = -1.5 + 3.0 * py / 399.0
        for px in range(w):
            x = -2.0 + 3.0 * px / 399.0
            zx = 0.0
            zy = 0.0
            it = 0
            while it < max_iter and zx * zx + zy * zy <= 4.0:
                zx, zy = zx * zx - zy * zy + x, 2.0 * zx * zy + y
                it += 1
            total_iters += it
            if it < max_iter:
                escaped += 1
    print(f"iters={total_iters} escaped={escaped}")


if __name__ == "__main__":
    main()
