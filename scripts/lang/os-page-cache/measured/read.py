"""One-off measurement: read the same file pages cold, then again (warm). Not run by check.py.

Usage: python3 read.py <empty work dir on a real disk, not tmpfs> > read.txt
It writes a file, flushes it, and asks the kernel to drop its cached pages
(posix_fadvise DONTNEED), so the first round must go to disk. Readahead is turned off
(POSIX_FADV_RANDOM), so each read is one page, as a database lookup would be.
"""
import os
import platform
import random
import statistics
import sys
import time

PAGE, FILE_PAGES, READS, ROUNDS = 4096, 65536, 2000, 5

path = os.path.join(sys.argv[1], "node-pages.bin")
with open(path, "wb") as f:
    for _ in range(FILE_PAGES):
        f.write(os.urandom(PAGE))
    f.flush()
    os.fsync(f.fileno())

fd = os.open(path, os.O_RDONLY)


def timed(offsets):
    t = time.perf_counter()
    for off in offsets:
        assert len(os.pread(fd, PAGE, off)) == PAGE
    return (time.perf_counter() - t) * 1000


rng = random.Random(7)
first, second = [], []
for _ in range(ROUNDS):
    os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
    os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_RANDOM)
    offsets = [p * PAGE for p in rng.sample(range(FILE_PAGES), READS)]
    first.append(timed(offsets))
    second.append(timed(offsets))
os.close(fd)
os.remove(path)

print(f"machine {platform.system()} {platform.release()}, python {platform.python_version()}")
print(f"file_mib {FILE_PAGES * PAGE // 2**20} page_bytes {PAGE} reads {READS} rounds {ROUNDS}")
print("first_ms_each_round " + " ".join(f"{x:.1f}" for x in first))
print("second_ms_each_round " + " ".join(f"{x:.2f}" for x in second))
print(f"first_read_ms {statistics.median(first):.1f}")
print(f"second_read_ms {statistics.median(second):.2f}")
