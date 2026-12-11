# Port scanner (Python, socket): sequential TCP connect scan.
import socket

found = 0
for port in range(20000, 25000):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.2):
            print(f"open {port}")
            found += 1
    except OSError:
        pass
print(f"open_count={found} scanned=5000")
