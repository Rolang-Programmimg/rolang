// bench.rs -- Rust entry in the benchmarks/ speed test (see bench.ro).
fn fib(n: i64) -> i64 {
    if n < 2 { n } else { fib(n - 1) + fib(n - 2) }
}

fn sieve(n: i64) -> i64 {
    let mut is_prime = vec![true; (n + 1) as usize];
    let mut p: i64 = 2;
    while p * p <= n {
        if is_prime[p as usize] {
            let mut m: i64 = p * p;
            while m <= n {
                is_prime[m as usize] = false;
                m += p;
            }
        }
        p += 1;
    }
    let mut count: i64 = 0;
    let mut sum: i64 = 0;
    for i in 2..=n {
        if is_prime[i as usize] {
            count += 1;
            sum += i;
        }
    }
    count * 100000000 + sum % 100000000
}

fn mandel(w: i64, h: i64, max_iter: i64) -> i64 {
    let mut total: i64 = 0;
    for y in 0..h {
        for x in 0..w {
            let cx = x as f64 * 3.5 / w as f64 - 2.5;
            let cy = y as f64 * 3.5 / h as f64 - 1.75;
            let (mut zx, mut zy) = (0.0f64, 0.0f64);
            let mut iter: i64 = 0;
            while zx * zx + zy * zy <= 4.0 && iter < max_iter {
                let nx = zx * zx - zy * zy + cx;
                zy = 2.0 * zx * zy + cy;
                zx = nx;
                iter += 1;
            }
            total += iter;
        }
    }
    total
}

fn main() {
    println!("fib={}", fib(32));
    println!("sieve={}", sieve(5000000));
    println!("mandel={}", mandel(600, 600, 200));
}
