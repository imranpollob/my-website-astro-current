"""Toy Bloom filters, and the Ethereum logs filter as the Yellow Paper defines it."""
import hashlib
import math

from Crypto.Hash import keccak


def kec(data: bytes) -> bytes:
    return keccak.new(digest_bits=256, data=data).digest()


assert kec(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"


# ---------- the 16-bit toy used for the pictures ----------
TOY_BITS = 16


def toy_positions(name: str) -> list[int]:
    """Three positions from one Keccak hash: the same slicing as Ethereum, but modulo 16."""
    h = kec(name.encode())
    return [int.from_bytes(h[i:i + 2], "big") % TOY_BITS for i in (0, 2, 4)]


def toy_add(bits: set, name: str) -> set:
    return bits | set(toy_positions(name))


def toy_check(bits: set, name: str) -> bool:
    return all(p in bits for p in toy_positions(name))


# ---------- a general filter: m bits, k probes ----------
class Bloom:
    def __init__(self, m: int, k: int):
        self.m, self.k, self.bits = m, k, bytearray(m)

    def positions(self, key: str):
        d = hashlib.blake2b(key.encode()).digest()  # 64 bytes: up to 16 probes
        return [int.from_bytes(d[4 * i:4 * i + 4], "big") % self.m for i in range(self.k)]

    def add(self, key: str):
        for p in self.positions(key):
            self.bits[p] = 1

    def maybe(self, key: str) -> bool:
        return all(self.bits[p] for p in self.positions(key))


def best_k(bits_per_key: float) -> int:
    return max(1, round(bits_per_key * math.log(2)))


def formula(m: int, k: int, n: int) -> float:
    """False positive rate: a probe bit is still zero with chance (1 - 1/m) to the power k n."""
    return (1 - (1 - 1 / m) ** (k * n)) ** k


# ---------- the Ethereum header filter: 2048 bits, three per item ----------
ETH_BITS = 2048


def eth_positions(item: bytes) -> list[int]:
    h = kec(item)
    return [int.from_bytes(h[i:i + 2], "big") % ETH_BITS for i in (0, 2, 4)]


def eth_add(bloom: int, item: bytes) -> int:
    for p in eth_positions(item):
        bloom |= 1 << p  # position p counted from the low end of the 256-byte big-endian value
    return bloom


def eth_maybe(bloom: int, item: bytes) -> bool:
    return all(bloom >> p & 1 for p in eth_positions(item))


def eth_bloom(logs) -> int:
    """logs: list of (address bytes, [topic bytes])."""
    b = 0
    for address, topics in logs:
        for item in [address, *topics]:
            b = eth_add(b, item)
    return b


def topic_of(event: str) -> bytes:
    return kec(event.encode())


def padded(address: bytes) -> bytes:
    """An indexed address becomes a 32-byte topic: twelve zero bytes, then the address."""
    return bytes(12) + address


def who(name: str) -> bytes:
    """A made-up 20-byte address for a toy actor."""
    return kec(("toy:" + name).encode())[-20:]


TRANSFER = topic_of("Transfer(address,address,uint256)")
APPROVAL = topic_of("Approval(address,address,uint256)")
