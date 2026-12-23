/* One-off timing for the os-cpu-caches short. Not run by check.py.
 *
 *   gcc -O2 -fno-tree-vectorize -pthread order.c -o order && ./order > order.out
 *
 * scan:    one loop, sum += balance[index[i]]. Only the order of index[] differs:
 *          account order, or ordered by a hash of the account number.
 * record:  sum one field of 64-byte records, against a packed array of just that field.
 * sharing: two threads on two physical cores, each adding to its own counter,
 *          counters 8 bytes apart (same cache line) or 64 bytes apart.
 */
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define RUNS 9
#define BIG (16u * 1000 * 1000)   /* balances: 128 MB, plus 64 MB of index */
#define SMALL 2000u               /* 16 KB of balances, 8 KB of index */
#define RECS (8u * 1000 * 1000)   /* records: 512 MB */
#define ADDS 200000000ull

typedef struct { uint64_t balance; unsigned char rest[56]; } record;
static volatile uint64_t sink;

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static int cmp_double(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

static double median(double *v) {
    qsort(v, RUNS, sizeof *v, cmp_double);
    return v[RUNS / 2];
}

static uint64_t mix(uint64_t x) { /* splitmix64 finaliser, used as the hash */
    x += 0x9e3779b97f4a7c15ull;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ull;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebull;
    return x ^ (x >> 31);
}

typedef struct { uint64_t hash; uint32_t account; } pair;
static int cmp_pair(const void *a, const void *b) {
    const pair *x = a, *y = b;
    return (x->hash > y->hash) - (x->hash < y->hash);
}

__attribute__((noinline)) static uint64_t sum_by(const uint64_t *bal, const uint32_t *idx, size_t n) {
    uint64_t s = 0;
    for (size_t i = 0; i < n; i++) s += bal[idx[i]];
    return s;
}

__attribute__((noinline)) static uint64_t sum_records(const record *r, size_t n) {
    uint64_t s = 0;
    for (size_t i = 0; i < n; i++) s += r[i].balance;
    return s;
}

__attribute__((noinline)) static uint64_t sum_column(const uint64_t *bal, size_t n) {
    uint64_t s = 0;
    for (size_t i = 0; i < n; i++) s += bal[i];
    return s;
}

/* Seconds for `reps` passes, median of RUNS, after one warm-up pass. */
static double time_scan(const uint64_t *bal, const uint32_t *idx, size_t n, int reps) {
    double v[RUNS];
    sink = sum_by(bal, idx, n);
    for (int r = 0; r < RUNS; r++) {
        double t = now();
        for (int k = 0; k < reps; k++) sink = sum_by(bal, idx, n);
        v[r] = now() - t;
    }
    return median(v);
}

static void scan(const char *label, size_t n, int reps) {
    uint64_t *bal = malloc(n * sizeof *bal);
    uint32_t *order = malloc(n * sizeof *order), *hashed = malloc(n * sizeof *hashed);
    pair *p = malloc(n * sizeof *p);
    for (size_t i = 0; i < n; i++) {
        bal[i] = i % 1000;
        order[i] = i;
        p[i].hash = mix(i);
        p[i].account = i;
    }
    qsort(p, n, sizeof *p, cmp_pair);
    for (size_t i = 0; i < n; i++) hashed[i] = p[i].account;
    free(p);
    if (sum_by(bal, order, n) != sum_by(bal, hashed, n)) { puts("sums differ"); exit(1); }
    double a = time_scan(bal, order, n, reps), b = time_scan(bal, hashed, n, reps);
    double per = (double)n * reps;
    printf("%s balances=%zu account_order_ns=%.3f hash_order_ns=%.3f ratio=%.2f account_order_ms=%.1f hash_order_ms=%.1f\n",
           label, n, a / per * 1e9, b / per * 1e9, b / a, a / reps * 1e3, b / reps * 1e3);
    free(bal); free(order); free(hashed);
}

static void layout(void) {
    record *r = malloc((size_t)RECS * sizeof *r);
    uint64_t *col = malloc((size_t)RECS * sizeof *col);
    for (size_t i = 0; i < RECS; i++) {
        r[i].balance = i % 1000;
        for (int k = 0; k < 56; k++) r[i].rest[k] = 1;
        col[i] = i % 1000;
    }
    double a[RUNS], b[RUNS];
    sink = sum_records(r, RECS); sink = sum_column(col, RECS);
    for (int k = 0; k < RUNS; k++) {
        double t = now(); sink = sum_records(r, RECS); a[k] = now() - t;
        t = now(); sink = sum_column(col, RECS); b[k] = now() - t;
    }
    double x = median(a), y = median(b);
    printf("layout balances=%u record_bytes=%zu record_ms=%.1f column_ms=%.1f ratio=%.2f\n",
           RECS, sizeof(record), x * 1e3, y * 1e3, x / y);
    free(r); free(col);
}

static struct { _Alignas(64) volatile uint64_t c[16]; } counters;
typedef struct { int cpu, slot; } job;

static void *adder(void *arg) {
    job *j = arg;
    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(j->cpu, &set);
    if (pthread_setaffinity_np(pthread_self(), sizeof set, &set)) { puts("pin failed"); exit(1); }
    for (uint64_t i = 0; i < ADDS; i++) counters.c[j->slot]++;
    return NULL;
}

static double two_adders(int slot_b) {
    double v[RUNS];
    for (int r = 0; r < RUNS; r++) {
        job a = {0, 0}, b = {1, slot_b};
        pthread_t x, y;
        double t = now();
        pthread_create(&x, NULL, adder, &a);
        pthread_create(&y, NULL, adder, &b);
        pthread_join(x, NULL);
        pthread_join(y, NULL);
        v[r] = now() - t;
    }
    return median(v);
}

static void print_file(const char *label, const char *path) {
    char buf[128] = "?";
    FILE *f = fopen(path, "r");
    if (f) { if (fgets(buf, sizeof buf, f)) buf[strcspn(buf, "\n")] = 0; fclose(f); }
    printf("%s=%s\n", label, buf);
}

int main(void) {
    char model[128] = "?", line_[256];
    FILE *f = fopen("/proc/cpuinfo", "r");
    while (f && fgets(line_, sizeof line_, f))
        if (!strncmp(line_, "model name", 10)) { snprintf(model, sizeof model, "%s", strchr(line_, ':') + 2); break; }
    if (f) fclose(f);
    model[strcspn(model, "\n")] = 0;
    printf("cpu=%s\n", model);
    printf("line_bytes=%ld l1d_bytes=%ld l2_bytes=%ld l3_bytes=%ld\n", sysconf(_SC_LEVEL1_DCACHE_LINESIZE),
           sysconf(_SC_LEVEL1_DCACHE_SIZE), sysconf(_SC_LEVEL2_CACHE_SIZE), sysconf(_SC_LEVEL3_CACHE_SIZE));
    print_file("cpu0_siblings", "/sys/devices/system/cpu/cpu0/topology/thread_siblings_list");
    print_file("cpu1_siblings", "/sys/devices/system/cpu/cpu1/topology/thread_siblings_list");
    scan("large", BIG, 1);
    scan("small", SMALL, 20000);
    layout();
    double same = two_adders(1), apart = two_adders(8);
    printf("sharing adds_each=%llu same_line_ms=%.0f separate_lines_ms=%.0f ratio=%.2f\n",
           (unsigned long long)ADDS, same * 1e3, apart * 1e3, same / apart);
    return 0;
}
