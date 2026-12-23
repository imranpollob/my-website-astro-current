/* One-off measurement, not run by the checker. Its saved output is trips.txt.
 *
 *   gcc -O2 -o /tmp/trips trips.c && /tmp/trips /tmp/trips.dat
 *
 * 1. The same tiny function, called directly and then as a system call (getpid through syscall(2),
 *    so the C library cannot answer it from a cache).
 * 2. One 1 MiB file, already in the page cache, read with read(2) in 1, 4096 and 65536 byte chunks.
 * Each figure is the best of 7 runs.
 */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

#define CALLS 2000000
#define SIZE (1 << 20)
#define RUNS 7

static volatile long sink;
__attribute__((noinline)) static long plain(long x) { __asm__ volatile(""); return x + 1; }

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

int main(int argc, char **argv) {
    static char buf[65536];
    double best_fn = 1e18, best_sys = 1e18;
    for (int r = 0; r < RUNS; r++) {
        double t = now();
        for (long i = 0; i < CALLS; i++) sink = plain(i);
        double d = (now() - t) / CALLS;
        if (d < best_fn) best_fn = d;
        t = now();
        for (long i = 0; i < CALLS; i++) sink = syscall(SYS_getpid);
        d = (now() - t) / CALLS;
        if (d < best_sys) best_sys = d;
    }
    printf("function_call_ns %.2f\n", best_fn);
    printf("system_call_ns %.2f\n", best_sys);

    int fd = open(argv[1], O_CREAT | O_TRUNC | O_WRONLY, 0600);
    for (int i = 0; i < SIZE / 65536; i++)
        if (write(fd, buf, 65536) != 65536) return 1;
    close(fd);

    int chunks[] = {1, 4096, 65536};
    for (int c = 0; c < 3; c++) {
        double best = 1e18;
        long calls = 0;
        for (int r = 0; r < RUNS; r++) {
            fd = open(argv[1], O_RDONLY);
            long total = 0, n;
            calls = 0;
            double t = now();
            while ((n = read(fd, buf, chunks[c])) > 0) { total += n; calls++; }
            double d = now() - t;
            close(fd);
            if (total != SIZE) return 2;
            if (d < best) best = d;
        }
        printf("read_%d_calls %ld\n", chunks[c], calls);
        printf("read_%d_us %.1f\n", chunks[c], best / 1000);
    }
    unlink(argv[1]);
    return 0;
}
