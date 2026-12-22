"""Shared helpers: curves y^2 = x^3 + 7 (secp256k1 and a toy), hashes and address encodings.
Parameters of secp256k1 are from SEC 2, section 2.4.1."""
import hashlib

from Crypto.Hash import RIPEMD160, keccak

P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

# A toy curve for pictures only: the same equation over the numbers mod 43.
TOY_P, TOY_N, TOY_G = 43, 31, (2, 12)


def add(a, b, p=P):
    """Add two points; None is the point at infinity."""
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0] and (a[1] + b[1]) % p == 0:
        return None
    if a == b:
        s = 3 * a[0] * a[0] * pow(2 * a[1], -1, p) % p
    else:
        s = (b[1] - a[1]) * pow(b[0] - a[0], -1, p) % p
    x = (s * s - a[0] - b[0]) % p
    return (x, (s * (a[0] - x) - a[1]) % p)


def mul(k, point=G, p=P):
    """Double-and-add. Returns (result, doublings, additions)."""
    result, doublings, additions = point, 0, 0
    for bit in bin(k)[3:]:
        result = add(result, result, p)
        doublings += 1
        if bit == "1":
            result = add(result, point, p)
            additions += 1
    return result, doublings, additions


def keccak256(data):
    return keccak.new(digest_bits=256, data=data).digest()


def pub_bytes(point):
    """x then y, 32 bytes each."""
    return point[0].to_bytes(32, "big") + point[1].to_bytes(32, "big")


def compressed(point):
    return bytes([2 + point[1] % 2]) + point[0].to_bytes(32, "big")


def eip55(hex40):
    """EIP-55: a letter is a capital when the matching nibble of keccak(lowercase hex) is 8 or more."""
    low = hex40.lower().removeprefix("0x")
    h = keccak256(low.encode()).hex()
    return "0x" + "".join(c.upper() if int(h[i], 16) >= 8 else c for i, c in enumerate(low))


def eth_address(point):
    return eip55(keccak256(pub_bytes(point))[-20:].hex())


def hash160(data):
    return RIPEMD160.new(hashlib.sha256(data).digest()).digest()


def base58check(version, payload):
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    raw = bytes([version]) + payload
    raw += hashlib.sha256(hashlib.sha256(raw).digest()).digest()[:4]
    n, out = int.from_bytes(raw, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = alphabet[r] + out
    return "1" * (len(raw) - len(raw.lstrip(b"\0"))) + out


CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _polymod(values):
    chk = 1
    for v in values:
        top = chk >> 25
        chk = (chk & 0x1FFFFFF) << 5 ^ v
        for i, g in enumerate([0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]):
            chk ^= g if (top >> i) & 1 else 0
    return chk


def segwit_v0(program, hrp="bc"):
    """BIP-173 bech32 address for a version 0 witness program."""
    data, acc, bits = [0], 0, 0
    for b in program:
        acc, bits = (acc << 8) | b, bits + 8
        while bits >= 5:
            bits -= 5
            data.append((acc >> bits) & 31)
    if bits:
        data.append((acc << (5 - bits)) & 31)
    expanded = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]
    mod = _polymod(expanded + data + [0] * 6) ^ 1
    check = [(mod >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(CHARSET[d] for d in data + check)
