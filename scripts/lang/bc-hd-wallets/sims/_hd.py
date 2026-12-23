"""BIP-39, BIP-32 and secp256k1 helpers. secp256k1 parameters are from SEC 2, section 2.4.1."""
import hashlib
import hmac
import os
import unicodedata

from Crypto.Hash import RIPEMD160, keccak

HERE = os.path.dirname(os.path.abspath(__file__))
P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
HARD = 2**31
ROUNDS = 2048  # BIP-39: PBKDF2 iteration count

with open(os.path.join(HERE, "english.txt")) as f:
    WORDS = f.read().split()
assert len(WORDS) == 2048


# ---------- curve ----------
def add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    if a == b:
        s = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else:
        s = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (s * s - a[0] - b[0]) % P
    return (x, (s * (a[0] - x) - a[1]) % P)


def point(k):
    result, step = None, G
    while k:
        if k & 1:
            result = add(result, step)
        step = add(step, step)
        k >>= 1
    return result


def ser_p(pt):
    """SEC 1 compressed form."""
    return bytes([2 + pt[1] % 2]) + pt[0].to_bytes(32, "big")


# ---------- BIP-39 ----------
def bits_of(entropy):
    """(entropy bits, checksum bits)."""
    n = len(entropy) * 8
    assert n % 32 == 0 and 128 <= n <= 256
    ent = format(int.from_bytes(entropy, "big"), f"0{n}b")
    digest = hashlib.sha256(entropy).digest()
    cs = format(int.from_bytes(digest, "big"), "0256b")[: n // 32]
    return ent, cs


def groups(entropy):
    ent, cs = bits_of(entropy)
    s = ent + cs
    assert len(s) % 11 == 0
    return [s[i : i + 11] for i in range(0, len(s), 11)]


def mnemonic(entropy):
    return " ".join(WORDS[int(g, 2)] for g in groups(entropy))


def valid(sentence):
    """True if every word is on the list and the checksum matches."""
    words = sentence.split()
    if len(words) not in (12, 15, 18, 21, 24) or any(w not in WORDS for w in words):
        return False
    s = "".join(format(WORDS.index(w), "011b") for w in words)
    n = len(s) * 32 // 33
    entropy = int(s[:n], 2).to_bytes(n // 8, "big")
    return bits_of(entropy)[1] == s[n:]


def seed(sentence, passphrase=""):
    nfkd = lambda t: unicodedata.normalize("NFKD", t).encode()
    return hashlib.pbkdf2_hmac("sha512", nfkd(sentence), nfkd("mnemonic" + passphrase), ROUNDS)


# ---------- BIP-32 ----------
def _hmac(key, data):
    out = hmac.new(key, data, hashlib.sha512).digest()
    return out[:32], out[32:]


def hash160(data):
    return RIPEMD160.new(hashlib.sha256(data).digest()).digest()


class Node:
    """An extended key. k is None for an extended public key."""

    def __init__(self, k, K, chain, depth=0, parent=b"\0" * 4, number=0):
        self.k, self.K, self.chain = k, K, chain
        self.depth, self.parent, self.number = depth, parent, number

    def neuter(self):
        return Node(None, self.K, self.chain, self.depth, self.parent, self.number)

    def child(self, i):
        fp = hash160(ser_p(self.K))[:4]
        if i >= HARD:
            if self.k is None:
                raise ValueError("a public key cannot make a hardened child")
            data = b"\0" + self.k.to_bytes(32, "big")
        else:
            data = ser_p(self.K)
        left, chain = _hmac(self.chain, data + i.to_bytes(4, "big"))
        t = int.from_bytes(left, "big")
        assert t < N
        if self.k is None:
            K = add(point(t), self.K)
            assert K is not None
            return Node(None, K, chain, self.depth + 1, fp, i)
        k = (t + self.k) % N
        assert k
        return Node(k, point(k), chain, self.depth + 1, fp, i)

    def path(self, text):
        node = self
        for part in text.split("/"):
            if part == "m":
                continue
            hard = part.endswith("'")
            node = node.child(int(part.rstrip("'")) + (HARD if hard else 0))
        return node

    def serialize(self):
        private = self.k is not None
        version = bytes.fromhex("0488ade4" if private else "0488b21e")
        key = b"\0" + self.k.to_bytes(32, "big") if private else ser_p(self.K)
        raw = version + bytes([self.depth]) + self.parent + self.number.to_bytes(4, "big") + self.chain + key
        return base58check(raw)


def master(seed_bytes):
    left, chain = _hmac(b"Bitcoin seed", seed_bytes)
    k = int.from_bytes(left, "big")
    assert 0 < k < N
    return Node(k, point(k), chain)


def base58check(raw):
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    raw += hashlib.sha256(hashlib.sha256(raw).digest()).digest()[:4]
    n, out = int.from_bytes(raw, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = alphabet[r] + out
    return "1" * (len(raw) - len(raw.lstrip(b"\0"))) + out


# ---------- Ethereum address (part 4) ----------
def eth_address(pt):
    k = lambda d: keccak.new(digest_bits=256, data=d).digest()
    low = k(pt[0].to_bytes(32, "big") + pt[1].to_bytes(32, "big"))[-20:].hex()
    h = k(low.encode()).hex()
    return "0x" + "".join(c.upper() if int(h[i], 16) >= 8 else c for i, c in enumerate(low))
