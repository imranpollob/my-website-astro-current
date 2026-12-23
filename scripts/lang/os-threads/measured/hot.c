/* One-off measurement, not run by check.py: the queue of verify.c, but each job is tiny
 * (one SHA-256 of four bytes), so the threads mostly fight over the queue lock.
 *   gcc -O2 hot.c -o /tmp/hot -lcrypto -lpthread && taskset -c 0-3 /tmp/hot
 */
#include <openssl/ec.h>
#include <openssl/ecdsa.h>
#include <openssl/obj_mac.h>
#include <openssl/sha.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 2000000
#define RUNS 5

static EC_KEY *key;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static int next_job;

static void *worker(void *arg)
{
    for (;;) {
        pthread_mutex_lock(&lock);
        int i = next_job < N ? next_job++ : -1;
        pthread_mutex_unlock(&lock);
        if (i < 0)
            return NULL;
        unsigned char d[32];
        SHA256((unsigned char *)&i, sizeof i, d);
    }
}

static double now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static int cmp(const void *a, const void *b)
{
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

int main(void)
{
    static const int counts[] = {1, 2, 4, 8, 40, 400};
    static pthread_t th[400];
    for (int c = 0; c < 6; c++) {
        double took[RUNS];
        for (int r = 0; r < RUNS; r++) {
            next_job = 0;
            double start = now();
            for (int t = 0; t < counts[c]; t++)
                pthread_create(&th[t], NULL, worker, NULL);
            for (int t = 0; t < counts[c]; t++)
                pthread_join(th[t], NULL);
            took[r] = now() - start;
        }
        qsort(took, RUNS, sizeof took[0], cmp);
        printf("threads %d median_ms %.1f jobs %d\n", counts[c], took[RUNS / 2] * 1e3, N);
    }
    return 0;
}
