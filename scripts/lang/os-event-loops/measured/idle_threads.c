/* One-off measurement: what do 10,000 idle threads cost on one machine?
 * Each thread blocks in read() on its own quiet socket, like one thread per connection.
 * Build and run: gcc -O2 -pthread idle_threads.c -o idle_threads && ./idle_threads
 * (raise the open-files limit first: ulimit -n 30000) */
#define _GNU_SOURCE
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define N 10000

static long field(const char *file, const char *key) {
    char line[256];
    long v = -1;
    FILE *f = fopen(file, "r");
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) v = atol(line + strlen(key));
    if (f) fclose(f);
    return v;
}

static void *wait_one(void *arg) {
    char c;
    if (read((int)(long)arg, &c, 1) < 0) perror("read");
    return NULL;
}

int main(void) {
    static int fds[N][2];
    static pthread_t th[N];
    for (int i = 0; i < N; i++)
        if (socketpair(AF_UNIX, SOCK_STREAM, 0, fds[i])) { perror("socketpair"); return 1; }
    long vm0 = field("/proc/self/status", "VmSize:"), rss0 = field("/proc/self/status", "VmRSS:");
    long ks0 = field("/proc/meminfo", "KernelStack:");
    for (int i = 0; i < N; i++)
        if (pthread_create(&th[i], NULL, wait_one, (void *)(long)fds[i][0])) { perror("pthread_create"); return 1; }
    sleep(2);
    long vm1 = field("/proc/self/status", "VmSize:"), rss1 = field("/proc/self/status", "VmRSS:");
    long ks1 = field("/proc/meminfo", "KernelStack:");
    pthread_attr_t a;
    size_t stack = 0;
    pthread_getattr_default_np(&a);
    pthread_attr_getstacksize(&a, &stack);
    printf("threads %d\n", N);
    printf("default_stack_kib %zu\n", stack / 1024);
    printf("virtual_added_kib %ld\n", vm1 - vm0);
    printf("resident_added_kib %ld\n", rss1 - rss0);
    printf("kernel_stack_added_kib %ld\n", ks1 - ks0);
    for (int i = 0; i < N; i++) if (write(fds[i][1], "x", 1) != 1) perror("write");
    for (int i = 0; i < N; i++) pthread_join(th[i], NULL);
    return 0;
}
