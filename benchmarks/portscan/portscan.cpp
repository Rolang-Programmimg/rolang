// Port scanner (C++, POSIX sockets): sequential TCP connect scan.
#include <arpa/inet.h>
#include <cerrno>
#include <cstring>
#include <fcntl.h>
#include <iostream>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>

int main() {
    int found = 0;
    for (int port = 20000; port < 25000; port++) {
        int fd = socket(AF_INET, SOCK_STREAM, 0);
        if (fd < 0) continue;
        int flags = fcntl(fd, F_GETFL, 0);
        fcntl(fd, F_SETFL, flags | O_NONBLOCK);
        sockaddr_in a{};
        a.sin_family = AF_INET;
        a.sin_port = htons(static_cast<unsigned short>(port));
        inet_pton(AF_INET, "127.0.0.1", &a.sin_addr);
        int r = connect(fd, reinterpret_cast<sockaddr *>(&a), sizeof a), ok = 0;
        if (r == 0) ok = 1;
        else if (errno == EINPROGRESS) {
            pollfd p{fd, POLLOUT, 0};
            if (poll(&p, 1, 200) > 0) {
                int err = 0; socklen_t el = sizeof err;
                if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &err, &el) == 0 && err == 0) ok = 1;
            }
        }
        if (ok) { std::cout << "open " << port << "\n"; found++; }
        close(fd);
    }
    std::cout << "open_count=" << found << " scanned=5000\n";
    return 0;
}
