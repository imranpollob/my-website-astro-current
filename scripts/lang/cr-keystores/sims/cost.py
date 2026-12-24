"""Memory and time arithmetic for scrypt, and a wide check that scrypt is far slower than SHA-256."""
import hashlib
import math
import time

from Crypto.Protocol.KDF import scrypt

R = 8
STANDARD_N = 2**18  # geth StandardScryptN, p = 1
LIGHT_N = 2**12     # geth LightScryptN, p = 6
MIB = 1024 * 1024


def memory(n, r=R):
    return 128 * r * n


assert memory(STANDARD_N) == 256 * MIB and memory(LIGHT_N) == 4 * MIB
for label, n in (("standard", STANDARD_N), ("light", LIGHT_N)):
    print(f"{label}: n={n}, memory per guess {memory(n) // MIB} MiB, guesses at once in 16 GiB: {16 * 1024 * MIB // memory(n)}")

# How many choices, counted in bits (the card on passwords and keys).
letters = 8 * math.log2(26)
listed = math.log2(1_000_000)
assert round(letters) == 38 and round(listed) == 20 and letters < 128
print(f"eight random lowercase letters: {26**8} choices, about {letters:.0f} bits; a list of a million words: about {listed:.0f} bits; a key: 128 bits")


def best(fn, rounds):
    t = []
    for _ in range(rounds):
        a = time.perf_counter()
        fn()
        t.append(time.perf_counter() - a)
    return min(t)


sha = best(lambda: [hashlib.sha256(b"x" * 12).digest() for _ in range(10000)], 5) / 10000
slow = best(lambda: scrypt(b"password", b"salt" * 8, 32, 2**14, R, 1), 3)
assert slow / sha > 1000
print("one scrypt guess at n = 2 to the 14 costs over 1000 SHA-256 hashes: yes")
