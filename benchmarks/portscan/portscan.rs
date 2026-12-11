// Port scanner (Rust, std::net): sequential TCP connect scan.
use std::net::{IpAddr, SocketAddr, TcpStream};
use std::time::Duration;

fn main() {
    let host: IpAddr = "127.0.0.1".parse().unwrap();
    let timeout = Duration::from_millis(200);
    let mut found = 0;
    for port in 20000..25000u16 {
        let addr = SocketAddr::new(host, port);
        if TcpStream::connect_timeout(&addr, timeout).is_ok() {
            println!("open {}", port);
            found += 1;
        }
    }
    println!("open_count={} scanned=5000", found);
}
