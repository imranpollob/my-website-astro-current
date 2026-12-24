"""A toy signing service that checks a tag on each request. A model for the cards, not any real service.

The request shape and the order of checks (tag first, number second) follow Part 2's toy exchange. The tag here is
HMAC-SHA-256, 32 bytes. Instead of a clock, the server reports how many bytes its compare looked at: a stand-in
for time, with no noise. sims/noise.py adds noise.
"""
import hashlib
import hmac
import random

SECRET = random.Random(7).randbytes(32)   # shared by the caller and the signer
TAG_LEN = 32
FORGED = b"nonce=1002&to=mallory&amount=100"


def tag_of(data: bytes) -> bytes:
    return hmac.new(SECRET, data, hashlib.sha256).digest()


def early_exit(expected: bytes, given: bytes):
    """Stop at the first mismatch. Returns (equal, bytes looked at)."""
    looked = 0
    for a, b in zip(expected, given):
        looked += 1
        if a != b:
            return False, looked
    return len(expected) == len(given), looked


def constant_time(expected: bytes, given: bytes):
    """Look at every byte; only remember whether any differed. (Real code: use the library's compare.)"""
    looked = 0
    differ = 0
    for a, b in zip(expected, given):
        looked += 1
        differ |= a ^ b
    return differ == 0 and len(expected) == len(given), looked


class Signer:
    def __init__(self, compare=early_exit, last_nonce=1001):
        self.compare = compare
        self.last_nonce = last_nonce
        self.paid = []

    def handle(self, data: bytes, tag: bytes):
        """Returns (status, steps). A refused tag changes nothing, so a caller can try again."""
        ok, steps = self.compare(tag_of(data), tag)
        if not ok:
            return "bad tag", steps
        nonce = int(data.split(b"&")[0].split(b"=")[1])
        if nonce <= self.last_nonce:
            return "old nonce", steps
        self.last_nonce = nonce
        self.paid.append(data)
        return "signed", steps


def recover(signer: Signer, data: bytes, order_seed: int = 7):
    """Mallory's side: build the tag for `data` one byte at a time, from step counts only.

    Returns (tag found or None, requests sent, per-byte tries)."""
    rng = random.Random(order_seed)
    found = bytearray()
    tries, per_byte = 0, []
    for i in range(TAG_LEN):
        values = list(range(256))
        rng.shuffle(values)
        hit = None
        for n, v in enumerate(values, 1):
            guess = bytes(found) + bytes([v]) + bytes(TAG_LEN - i - 1)
            status, steps = signer.handle(data, guess)
            tries += 1
            if status == "signed":
                per_byte.append(n)
                return guess, tries, per_byte
            if steps > i + 1:          # looked past this byte, so this byte was right
                hit = v
                per_byte.append(n)
                break
        if hit is None:
            return None, tries, per_byte
        found.append(hit)
    return None, tries, per_byte
