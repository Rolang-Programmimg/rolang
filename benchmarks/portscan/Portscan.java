// Port scanner (Java, java.net.Socket): sequential TCP connect scan.
import java.net.InetSocketAddress;
import java.net.Socket;

public class Portscan {
    public static void main(String[] args) {
        int found = 0;
        for (int port = 20000; port < 25000; port++) {
            try (Socket s = new Socket()) {
                s.connect(new InetSocketAddress("127.0.0.1", port), 200);
                System.out.println("open " + port);
                found++;
            } catch (Exception ignored) {
                // closed or timed out
            }
        }
        System.out.println("open_count=" + found + " scanned=5000");
    }
}
