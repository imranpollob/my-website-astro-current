"""Every number the bc-hash-functions cards show. Imported by the sims and by figures.py."""
import hashlib
import random
from math import pi, sqrt

from Crypto.Hash import keccak


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def sha256_hex(text: str) -> str:
    return sha256(text.encode()).hex()


def sha3_256_hex(data: bytes) -> str:
    return hashlib.sha3_256(data).hexdigest()


def keccak256_hex(data: bytes) -> str:
    return keccak.new(digest_bits=256, data=data).hexdigest()


# ---------- avalanche ----------
MSG_A = "Alice pays Bob 5 coins"
MSG_B = "Alice pays Bob 6 coins"


def diff_bits(a: bytes, b: bytes) -> list[int]:
    """Positions (0 is the first, highest bit) where two digests differ."""
    x = int.from_bytes(a, "big") ^ int.from_bytes(b, "big")
    n = len(a) * 8
    return [i for i in range(n) if x >> (n - 1 - i) & 1]


def average_diff(pairs=1000):
    """Mean number of flipped bits when one character of a random message changes."""
    rng, letters, total = random.Random(7), "abcdefghijklmnopqrstuvwxyz ", 0
    for _ in range(pairs):
        m = [rng.choice(letters) for _ in range(30)]
        n = list(m)
        i = rng.randrange(30)
        n[i] = rng.choice([c for c in letters if c != n[i]])
        total += len(diff_bits(sha256("".join(m).encode()), sha256("".join(n).encode())))
    return total / pairs


# ---------- toy fingerprint: only the first 16 bits (4 hex characters) of SHA-256 ----------
TOY_BITS = 16


def toy(text: str) -> str:
    return sha256_hex(text)[: TOY_BITS // 4]


def toy_match(given: str, template: str):
    """A second message with the same toy fingerprint as `given`. Returns (message, tries)."""
    want, i = toy(given), 0
    while True:
        i += 1
        m = template.format(i)
        if m != given and toy(m) == want:
            return m, i


def toy_twins(template: str):
    """Any two messages with the same toy fingerprint. Returns (first, second, tries)."""
    seen, i = {}, 0
    while True:
        i += 1
        m = template.format(i)
        h = toy(m)
        if h in seen:
            return seen[h], m, i
        seen[h] = m


def toy_averages(trials=100):
    match = sum(toy_match(f"trial {t} message", f"trial {t} guess {{}}")[1] for t in range(trials)) / trials
    twins = sum(toy_twins(f"trial {t} note {{}}")[2] for t in range(trials)) / trials
    return match, twins


EXPECTED_MATCH = 2 ** TOY_BITS
EXPECTED_TWINS = sqrt(pi / 2 * 2 ** TOY_BITS)


# ---------- birthdays ----------
def shared_birthday(people: int) -> float:
    miss = 1.0
    for k in range(people):
        miss *= (365 - k) / 365
    return 1 - miss


# ---------- a guessable secret ----------
BID, CHOICES = 73, range(1, 101)


def plain_commit(bid: int) -> str:
    return sha256_hex(str(bid))


def guess_bid(fingerprint: str):
    """Mallory hashes every possible bid. Returns (bid or None, tries)."""
    for n, b in enumerate(CHOICES, 1):
        if plain_commit(b) == fingerprint:
            return b, n
    return None, len(CHOICES)


# Fixed only so the run repeats. A real secret comes from a secure random source.
SECRET = random.Random(7).randbytes(16).hex()


def salted_commit(bid: int, secret: str = SECRET) -> str:
    return sha256_hex(f"{bid}|{secret}")


# ---------- Bitcoin's first block ----------
# Header fields from Bitcoin Core, src/kernel/chainparams.cpp.
GENESIS_HASH = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"
MERKLE_ROOT = "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"


def genesis_header() -> bytes:
    le = lambda v: v.to_bytes(4, "little")
    return (le(1) + bytes(32) + bytes.fromhex(MERKLE_ROOT)[::-1]
            + le(1231006505) + le(0x1D00FFFF) + le(2083236893))


def genesis_hashes():
    """(first SHA-256, second SHA-256 as Bitcoin shows it: bytes reversed)."""
    first = sha256(genesis_header())
    return first.hex(), sha256(first)[::-1].hex()


# ---------- SHA-256 input sizes ----------
SHORT, LONG = "cat", "a" * 1_000_000

# ---------- padding (FIPS 202, B.2) ----------
# First padding byte after a whole number of bytes: SHA-3 appends the bits 01 before pad10*1.
PAD_KECCAK, PAD_SHA3 = 0x01, 0x06
