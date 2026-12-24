"""A toy exchange API that checks signed requests. A model for the cards, not any real exchange.

The tag has the shape Kraken documents for its Spot REST API (see sims/kat.py):
HMAC-SHA512(secret, path + SHA-256(nonce + body)). The rules around it are our toy's own:
the server keeps the highest nonce it has accepted, and when a field appears twice the last one wins.
"""
import hashlib
import hmac
import random

PATH = b"/withdraw"
SECRET = random.Random(7).randbytes(32)   # shared by Alice's program and the exchange
NONCE = 1001
COINS_IN_ACCOUNT = 500


def body(nonce, to="bob", amount=1):
    return f"nonce={nonce}&to={to}&amount={amount}".encode()


def fields(data: bytes) -> dict:
    """Split name=value pairs. A later field replaces an earlier one (our toy parser's rule)."""
    out = {}
    for part in data.split(b"&"):
        name, _, value = part.partition(b"=")
        out[name.decode("latin-1")] = value
    return out


def number(value: bytes) -> int:
    """Leading digits only, so padding bytes stuck on the end of a value are ignored (toy rule)."""
    digits = b""
    for ch in value:
        if not 48 <= ch <= 57:
            break
        digits += bytes([ch])
    return int(digits)


def sign(secret: bytes, path: bytes, data: bytes) -> bytes:
    nonce = fields(data)["nonce"]
    return hmac.new(secret, path + hashlib.sha256(nonce + data).digest(), hashlib.sha512).digest()


def naive_sign(secret: bytes, path: bytes, data: bytes) -> bytes:
    """The unsafe shortcut: SHA-256(secret + body). Only for the length extension card."""
    return hashlib.sha256(secret + data).digest()


def short_tag(message: bytes) -> str:
    """The first eight hex digits of HMAC-SHA-256, as the general idea cards show it."""
    return hmac.new(SECRET, message, hashlib.sha256).hexdigest()[:8]


def two_hashes(key: bytes, text: bytes, h=hashlib.sha256):
    """RFC 2104 written out: (inner, outer) = H(K^ipad + text), H(K^opad + inner). sims/kat.py checks it."""
    block = h().block_size
    if len(key) > block:
        key = h(key).digest()
    key = key.ljust(block, b"\x00")
    inner = h(bytes(k ^ 0x36 for k in key) + text).digest()
    return inner, h(bytes(k ^ 0x5C for k in key) + inner).digest()


def glued(account, amount):
    return f"{account}{amount}".encode()


def separated(account, amount):
    return f"to={account}&amount={amount}".encode()


class Exchange:
    def __init__(self, scheme=sign, nonce_first=False, last_nonce=1000):
        self.scheme = scheme
        self.nonce_first = nonce_first      # the wrong order: record the number before checking the tag
        self.last_nonce = last_nonce
        self.paid = []                      # (to, amount)

    def handle(self, data: bytes, tag: bytes, path: bytes = PATH) -> str:
        f = fields(data)
        nonce = number(f["nonce"])
        if self.nonce_first:
            if nonce <= self.last_nonce:
                return "old nonce"
            self.last_nonce = nonce
        if not hmac.compare_digest(self.scheme(SECRET, path, data), tag):
            return "bad tag"
        if not self.nonce_first:
            if nonce <= self.last_nonce:
                return "old nonce"
            self.last_nonce = nonce
        self.paid.append((f["to"].decode("latin-1"), number(f["amount"])))
        return "ok"
