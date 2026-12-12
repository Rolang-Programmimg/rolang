// sieve.rs -- Sieve of Eratosthenes in Rust.
// Vec<bool> array + nested marking loops. Prints the prime
// count, sum and largest prime up to 50,000,000.
// Same output as the other versions.
fn main() {
    let n: usize = 50000000;
    let mut comp = vec![false; n + 1];
    comp[0] = true;
    comp[1] = true;
    let mut p: usize = 2;
    while p * p <= n {
        if !comp[p] {
            let mut m = p * p;
            while m <= n {
                comp[m] = true;
                m += p;
            }
        }
        p += 1;
    }
    let mut count: i64 = 0;
    let mut sum: u64 = 0;
    let mut largest: usize = 0;
    for k in 2..=n {
        if !comp[k] {
            count += 1;
            sum += k as u64;
            largest = k;
        }
    }
    println!("count={} sum={} largest={}", count, sum, largest);
}
