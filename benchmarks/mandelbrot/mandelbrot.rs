// mandelbrot.rs -- Mandelbrot escape-time checksum in Rust.
// 400x400 grid over [-2,1] x [-1.5,1.5], max 200 iterations.
// Same output as the other versions.
fn main() {
    let (w, h, max_iter) = (400i64, 400i64, 200i64);
    let mut total_iters: u64 = 0;
    let mut escaped: i64 = 0;
    for py in 0..h {
        let y = -1.5 + 3.0 * py as f64 / 399.0;
        for px in 0..w {
            let x = -2.0 + 3.0 * px as f64 / 399.0;
            let (mut zx, mut zy) = (0.0f64, 0.0f64);
            let mut iter: i64 = 0;
            while iter < max_iter && zx * zx + zy * zy <= 4.0 {
                let nx = zx * zx - zy * zy + x;
                zy = 2.0 * zx * zy + y;
                zx = nx;
                iter += 1;
            }
            total_iters += iter as u64;
            if iter < max_iter {
                escaped += 1;
            }
        }
    }
    println!("iters={} escaped={}", total_iters, escaped);
}
