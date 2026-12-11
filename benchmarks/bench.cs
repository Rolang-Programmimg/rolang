// bench.cs -- C# entry in the benchmarks/ speed test (see bench.ro).
using System;

class Program
{
    static long Fib(long n) => n < 2 ? n : Fib(n - 1) + Fib(n - 2);

    static long Sieve(long n)
    {
        var isPrime = new bool[n + 1];
        Array.Fill(isPrime, true);
        for (long p = 2; p * p <= n; p++)
        {
            if (isPrime[p])
            {
                for (long m = p * p; m <= n; m += p)
                {
                    isPrime[m] = false;
                }
            }
        }
        long count = 0, sum = 0;
        for (long i = 2; i <= n; i++)
        {
            if (isPrime[i])
            {
                count++;
                sum += i;
            }
        }
        return count * 100000000L + sum % 100000000L;
    }

    static long Mandel(long w, long h, long maxIter)
    {
        long total = 0;
        for (long y = 0; y < h; y++)
        {
            for (long x = 0; x < w; x++)
            {
                double cx = x * 3.5 / (double)w - 2.5;
                double cy = y * 3.5 / (double)h - 1.75;
                double zx = 0.0, zy = 0.0;
                long iter = 0;
                while (zx * zx + zy * zy <= 4.0 && iter < maxIter)
                {
                    double nx = zx * zx - zy * zy + cx;
                    zy = 2.0 * zx * zy + cy;
                    zx = nx;
                    iter++;
                }
                total += iter;
            }
        }
        return total;
    }

    static void Main()
    {
        Console.WriteLine($"fib={Fib(32)}");
        Console.WriteLine($"sieve={Sieve(5000000)}");
        Console.WriteLine($"mandel={Mandel(600, 600, 200)}");
    }
}
