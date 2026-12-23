"""One-off measurement, not run by the checker: what the kernel reports for mapped memory.

Run on Linux: python3 -I mapping.py <scratch-dir on a disk file system>
Creates two files in the scratch dir and removes them. Values differ from machine to machine;
the saved run is in mapping.out.
"""
import mmap
import os
import platform
import random
import resource
import sys
import time

PAGE = os.sysconf("SC_PAGE_SIZE")
TB, GB, MB = 1024**4, 1024**3, 1024**2


def status(key):
    for line in open("/proc/self/status"):
        if line.startswith(key + ":"):
            return int(line.split()[1]) * 1024
    raise KeyError(key)


def faults():
    u = resource.getrusage(resource.RUSAGE_SELF)
    return u.ru_minflt, u.ru_majflt


def report(label, **values):
    print(label, " ".join(f"{k}={v}" for k, v in values.items()))


def anonymous(touch=25_000):
    size = GB
    pages = random.Random(7).sample(range(size // PAGE), touch)
    v0, r0 = status("VmSize"), status("VmRSS")
    m = mmap.mmap(-1, size, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
    m.madvise(mmap.MADV_NOHUGEPAGE)
    v1, r1 = status("VmSize"), status("VmRSS")
    report("anon_mapped", size=size, virt_up=v1 - v0, res_up=r1 - r0)
    f0 = faults()
    for p in pages:
        m[p * PAGE] = 1
    f1 = faults()
    report("anon_touched", pages=touch, virt_up=status("VmSize") - v0, res_up=status("VmRSS") - r0,
           minor=f1[0] - f0[0], major=f1[1] - f0[1])
    m.close()


def huge_file(scratch, touch=10_000):
    path = os.path.join(scratch, "sparse-8tb.bin")
    with open(path, "wb") as f:
        f.truncate(8 * TB)
    try:
        fd = os.open(path, os.O_RDONLY)
        pages = random.Random(7).sample(range(8 * TB // PAGE), touch)
        v0, r0 = status("VmSize"), status("VmRSS")
        m = mmap.mmap(fd, 8 * TB, flags=mmap.MAP_SHARED, prot=mmap.PROT_READ)
        m.madvise(mmap.MADV_RANDOM)
        for p in pages:
            m[p * PAGE]
        report("file_8tb", pages=touch, virt=status("VmSize"), virt_up=status("VmSize") - v0,
               res=status("VmRSS"), res_up=status("VmRSS") - r0, page_tables=status("VmPTE"),
               on_disk=os.stat(path).st_blocks * 512)
        m.close()
        os.close(fd)
    finally:
        os.remove(path)


def cold_and_warm(scratch, touch=5_000):
    path = os.path.join(scratch, "data-256mb.bin")
    size = 256 * MB
    with open(path, "wb") as f:
        for _ in range(256):
            f.write(os.urandom(MB))
        f.flush()
        os.fsync(f.fileno())
    try:
        fd = os.open(path, os.O_RDONLY)
        pages = random.Random(7).sample(range(size // PAGE), touch)
        os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        for label in ("cold", "warm"):
            m = mmap.mmap(fd, size, flags=mmap.MAP_SHARED, prot=mmap.PROT_READ)
            m.madvise(mmap.MADV_RANDOM)
            f0 = faults()
            t0 = time.perf_counter()
            for p in pages:
                m[p * PAGE]
            dt = time.perf_counter() - t0
            f1 = faults()
            report(label, pages=touch, minor=f1[0] - f0[0], major=f1[1] - f0[1],
                   usec_per_touch=round(dt / touch * 1e6, 2))
            m.close()
        os.close(fd)
    finally:
        os.remove(path)


if __name__ == "__main__":
    scratch = sys.argv[1]
    cpu = next(l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
    report("machine", kernel=platform.release(), page=PAGE)
    print("cpu", cpu)
    anonymous()
    huge_file(scratch)
    cold_and_warm(scratch)
