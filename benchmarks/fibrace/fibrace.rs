// fibrace.rs -- Fibonacci checkpoints in Rust.
// Walks the recurrence once, capturing fib(8000000),
// fib(16000000) and fib(24000000) modulo 2^64 (wrapping).
// Same output as the other versions.
fn main() {
    let (mut a, mut b, mut m1, mut m2): (u64, u64, u64, u64) = (0, 1, 0, 0);
    for i in 1..=24000000u64 {
        let t = a.wrapping_add(b);
        a = b;
        b = t;
        if i == 8000000 {
            m1 = a;
        }
        if i == 16000000 {
            m2 = a;
        }
    }
    println!("v0={} v1={} v2={}", m1, m2, a);
}
