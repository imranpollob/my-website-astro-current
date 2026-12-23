"""One-off measurement: a memory limit on one Linux machine. Not run by check.py.

Run:  python3 -I scripts/lang/os-memory-pressure/measured/oom.py
It starts a child in a user cgroup limited to 200 MB, with no swap (systemd-run --user --scope).
The child first writes a 150 MB file, syncs it and reads it back (so its pages sit in the page
cache, charged to the cgroup), then
allocates private memory 10 MB at a time until the kernel stops it. The file is created on disk
next to this script, and removed at the end.
"""
import os
import subprocess
import sys

LIMIT_MB, FILE_MB, STEP_MB = 200, 150, 10
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "cachefile.tmp")


def stat(cg):
    s = dict(l.split() for l in open(cg + "/memory.stat"))
    return int(s["anon"]) // 2**20, int(s["file"]) // 2**20


def child():
    cg = "/sys/fs/cgroup" + open("/proc/self/cgroup").read().strip().split(":", 2)[2]
    print("limit_mb", int(open(cg + "/memory.max").read()) // 2**20, flush=True)
    with open(DATA, "wb") as f:
        for _ in range(FILE_MB):
            f.write(os.urandom(2**20))
        f.flush()
        os.fsync(f.fileno())
    with open(DATA, "rb") as f:
        while f.read(2**20):
            pass
    a, c = stat(cg)
    print(f"after_reading_file anon_mb {a} cache_mb {c}", flush=True)
    held = []
    for i in range(1, 100):
        b = bytearray(STEP_MB * 2**20)
        b[::4096] = b"\x01" * len(b[::4096])      # touch every page
        held.append(b)
        a, c = stat(cg)
        print(f"allocated_mb {i * STEP_MB} anon_mb {a} cache_mb {c}", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["child"]:
        child()
    else:
        # sh stays alive in the scope, so it can report how the child ended and the oom_kill count.
        sh = ('python3 -I "$0" child; echo "exit_status $?"; '
              'cg=/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup); grep "^oom_kill " $cg/memory.events; '
              'echo "machine_available_mb $(awk \'/MemAvailable/ {print int($2/1024)}\' /proc/meminfo)"')
        try:
            subprocess.run(["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={LIMIT_MB}M",
                            "-p", "MemorySwapMax=0", "-p", "OOMPolicy=continue", "sh", "-c", sh, os.path.abspath(__file__)], check=True)
        finally:
            if os.path.exists(DATA):
                os.remove(DATA)
