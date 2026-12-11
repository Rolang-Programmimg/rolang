// bench.java -- Java entry in the benchmarks/ speed test (see bench.ro).
import java.util.Arrays;

public class bench {
    static long fib(long n) {
        return n < 2 ? n : fib(n - 1) + fib(n - 2);
    }

    static long sieve(long n) {
        boolean[] isPrime = new boolean[(int) n + 1];
        Arrays.fill(isPrime, true);
        for (long p = 2; p * p <= n; p++) {
            if (isPrime[(int) p]) {
                for (long m = p * p; m <= n; m += p) {
                    isPrime[(int) m] = false;
                }
            }
        }
        long count = 0, sum = 0;
        for (long i = 2; i <= n; i++) {
            if (isPrime[(int) i]) {
                count++;
                sum += i;
            }
        }
        return count * 100000000L + sum % 100000000L;
    }

    static long mandel(long w, long h, long maxIter) {
        long total = 0;
        for (long y = 0; y < h; y++) {
            for (long x = 0; x < w; x++) {
                double cx = x * 3.5 / (double) w - 2.5;
                double cy = y * 3.5 / (double) h - 1.75;
                double zx = 0.0, zy = 0.0;
                long iter = 0;
                while (zx * zx + zy * zy <= 4.0 && iter < maxIter) {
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

    public static void main(String[] args) {
        System.out.println("fib=" + fib(32));
        System.out.println("sieve=" + sieve(5000000));
        System.out.println("mandel=" + mandel(600, 600, 200));
    }
}
