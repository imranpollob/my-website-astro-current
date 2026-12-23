"""One-off measurement: a CPU limit on one Linux machine. Not run by check.py.

Run:  python3 -I scripts/lang/os-containers/measured/throttle.py > scripts/lang/os-containers/measured/throttle.txt
Eight processes each need 0.2 s of processor time. They are started together, once with no limit and
once inside a user cgroup limited to two CPUs (systemd-run --user --scope -p CPUQuota=200%).
Five trials of each; the line printed is the median wall time, with the cgroup's own throttle counters
for that trial.
"""
import os
import subprocess
import sys
import time

WORKERS, CPU_S, TRIALS = 8, 0.2, 5


def cgroup():
    return "/sys/fs/cgroup" + open("/proc/self/cgroup").read().strip().split(":", 2)[2]


def stat():
    return {k: int(v) for k, v in (l.split() for l in open(cgroup() + "/cpu.stat"))}


def burst():
    r, w = os.pipe()
    kids = []
    for _ in range(WORKERS):
        pid = os.fork()
        if pid == 0:
            os.close(w)
            os.read(r, 1)                      # wait for the start signal
            end = time.process_time() + CPU_S
            while time.process_time() < end:
                pass
            os._exit(0)
        kids.append(pid)
    os.close(r)
    time.sleep(0.3)                            # let a fresh period begin with everyone waiting
    s0, t0 = stat(), time.monotonic()
    os.write(w, b"x" * WORKERS)
    for k in kids:
        os.waitpid(k, 0)
    t1, s1 = time.monotonic(), stat()
    os.close(w)
    return (t1 - t0) * 1000, s1.get("nr_throttled", 0) - s0.get("nr_throttled", 0), (s1.get("throttled_usec", 0) - s0.get("throttled_usec", 0)) / 1000


def child(mode):
    runs = sorted(burst() for _ in range(TRIALS))
    ms, n, thr = runs[TRIALS // 2]
    cpu_max = open(cgroup() + "/cpu.max").read().split() if os.path.exists(cgroup() + "/cpu.max") else ["max", "100000"]
    print(f"{mode} cpu_max {cpu_max[0]} period_us {cpu_max[1]} median_ms {ms:.0f} throttled_periods {n} throttled_ms {thr:.0f}", flush=True)


if __name__ == "__main__":
    if sys.argv[1:]:
        child(sys.argv[1])
    else:
        me = os.path.abspath(__file__)
        print(f"# workers {WORKERS} cpu_seconds_each {CPU_S} logical_cpus {os.cpu_count()} kernel {os.uname().release}")
        print(f"# load_average_before {os.getloadavg()[0]:.1f}", flush=True)
        for mode, props in (("no_limit", []), ("two_cpus", ["-p", "CPUQuota=200%"])):
            subprocess.run(["systemd-run", "--user", "--scope", "-q", *props, sys.executable, "-I", me, mode], check=True)
