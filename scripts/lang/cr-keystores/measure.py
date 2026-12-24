"""One-off measurement on one machine (not run by check.py). Writes measured.json, which figures.py reads.

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-keystores/measure.py
Best of several runs, one core, pycryptodome scrypt and hashlib SHA-256.
"""
import hashlib
import json
import os
import platform
import time

from Crypto.Protocol.KDF import scrypt


def best(fn, rounds):
    out = []
    for _ in range(rounds):
        a = time.perf_counter()
        fn()
        out.append(time.perf_counter() - a)
    return min(out)


N = 100_000
sha = best(lambda: [hashlib.sha256(b"sunshine12ab").digest() for _ in range(N)], 7) / N
standard = best(lambda: scrypt(b"testpassword", os.urandom(32), 32, 2**18, 8, 1), 5)
light = best(lambda: scrypt(b"testpassword", os.urandom(32), 32, 2**12, 8, 6), 5)
res = {"sha256_seconds": sha, "scrypt_standard_seconds": standard, "scrypt_light_seconds": light,
       "python": platform.python_version(), "load_1min": os.getloadavg()[0], "cpus": os.cpu_count()}
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "measured.json"), "w"), indent=2)
print(res)
