"""Shared proof of work helpers, following Bitcoin Core (pow.cpp, chain.cpp) and the whitepaper."""
import hashlib
import math
import struct

POW_LIMIT = int("00000000" + "f" * 56, 16)  # mainnet powLimit, chainparams.cpp
TIMESPAN = 14 * 24 * 60 * 60  # nPowTargetTimespan: two weeks
SPACING = 10 * 60  # nPowTargetSpacing: ten minutes
INTERVAL = TIMESPAN // SPACING


def dsha(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def header(prev, root, time, bits, nonce, version=1):
    """The 80-byte Bitcoin block header."""
    return struct.pack("<I32s32sIII", version, prev, root, time, bits, nonce)


def number(h):
    """A block hash read as a number (Bitcoin reads the bytes as little-endian)."""
    return int.from_bytes(h, "little")


def shown(h):
    """A block hash as Bitcoin prints it."""
    return h[::-1].hex()


def from_compact(bits):
    """arith_uint256::SetCompact, for the positive values used here."""
    size, word = bits >> 24, bits & 0x007FFFFF
    return word >> 8 * (3 - size) if size <= 3 else word << 8 * (size - 3)


def passes(h, target):
    """CheckProofOfWorkImpl: the hash must not be above the target."""
    return number(h) <= target


def work(target):
    """GetBitsProof in chain.cpp: the expected number of hashes for one block."""
    return (1 << 256) // (target + 1)


def retarget(old_target, actual_timespan):
    """CalculateNextWorkRequired, given the measured timespan in seconds."""
    span = min(max(actual_timespan, TIMESPAN // 4), TIMESPAN * 4)
    return min(old_target * span // TIMESPAN, POW_LIMIT)


def toy_target(zero_bits):
    """A very easy target: about one hash in 2 ** zero_bits passes."""
    return (1 << (256 - zero_bits)) - 1


def mine(prev, root, target, time=1_700_000_000, bits=0):
    """Try nonces from zero until the hash passes; return the nonce."""
    head = header(prev, root, time, bits, 0)[:76]
    nonce = 0
    while not passes(dsha(head + nonce.to_bytes(4, "little")), target):
        nonce += 1
    return nonce


def catch_up(q, z):
    """The C function in section 11 of the whitepaper, line for line."""
    p = 1.0 - q
    lam = z * (q / p)
    total = 1.0
    for k in range(z + 1):
        poisson = math.exp(-lam)
        for i in range(1, k + 1):
            poisson *= lam / i
        total -= poisson * (1 - (q / p) ** (z - k))
    return total
