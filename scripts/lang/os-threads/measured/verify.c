/* One-off measurement, not run by check.py: threads checking secp256k1 ECDSA signatures.
 * Every thread takes the next signature from one queue behind one mutex, then checks it
 * outside the lock. Run pinned to four physical cores:
 *   gcc -O2 verify.c -o /tmp/verify -lcrypto -lpthread && taskset -c 0-3 /tmp/verify
 */
#include <openssl/ec.h>
#include <openssl/ecdsa.h>
#include <openssl/obj_mac.h>
#include <openssl/sha.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 8000
#define RUNS 5

static EC_KEY *key;
static ECDSA_SIG *sigs[N];
static unsigned char hashes[N][32];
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
        if (ECDSA_do_verify(hashes[i], 32, sigs[i], key) != 1)
            abort();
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
    key = EC_KEY_new_by_curve_name(NID_secp256k1);
    EC_KEY_generate_key(key);
    for (int i = 0; i < N; i++) {
        SHA256((unsigned char *)&i, sizeof i, hashes[i]);
        sigs[i] = ECDSA_do_sign(hashes[i], 32, key);
    }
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
        printf("threads %d median_ms %.1f signatures %d\n", counts[c], took[RUNS / 2] * 1e3, N);
    }
    return 0;
}
