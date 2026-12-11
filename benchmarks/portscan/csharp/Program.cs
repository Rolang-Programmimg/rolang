// Port scanner (C#, System.Net.Sockets): sequential TCP connect scan.
using System;
using System.Net.Sockets;
using System.Threading;
using System.Threading.Tasks;

class Program
{
    static async Task Main()
    {
        int found = 0;
        for (int port = 20000; port < 25000; port++)
        {
            var client = new TcpClient();
            try
            {
                using var cts = new CancellationTokenSource(200);
                await client.ConnectAsync("127.0.0.1", port, cts.Token);
                Console.WriteLine($"open {port}");
                found++;
            }
            catch { /* closed or timed out */ }
            finally { client.Dispose(); }
        }
        Console.WriteLine($"open_count={found} scanned=5000");
    }
}
