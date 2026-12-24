"""Toy passkey wallet. A phone signs a WebAuthn-style assertion on P-256; a contract-like function checks it.

The shape of the signed bytes follows W3C WebAuthn: authenticator data, then SHA-256 of the client data, whose
"challenge" field carries what the wallet wants approved (here the payment hash). The verifier follows the
interface of EIP-7951's P256VERIFY: 160 bytes in; 32 bytes holding one on success; nothing on any failure; no revert.
It is a toy: no origin, flag or counter checks, and a real wallet contract needs more than this.
"""
import base64
import json

from Crypto.Hash import SHA256, keccak
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS

from _curves import SECRET
from _facts import P256VERIFY_INPUT_BYTES

PHONE = ECC.construct(curve="P-256", d=int.from_bytes(SHA256.new(b"toy phone key").digest(), "big"))
ONE = (1).to_bytes(32, "big")


def sha(b):
    return SHA256.new(b).digest()


def payment(text):
    return keccak.new(digest_bits=256, data=text).digest()


def b64url(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def phone_sign(challenge):
    client = json.dumps({"type": "webauthn.get", "challenge": b64url(challenge), "origin": "https://wallet.example"},
                        separators=(",", ":")).encode()
    auth = sha(b"wallet.example") + bytes([0x05]) + (7).to_bytes(4, "big")
    sig = DSS.new(PHONE, "deterministic-rfc6979").sign(SHA256.new(auth + sha(client)))
    return auth, client, sig


def p256verify(data):
    """Returns (call_succeeded, output). The call itself never fails."""
    if len(data) != P256VERIFY_INPUT_BYTES:
        return True, b""
    h, r, s, x, y = (data[i:i + 32] for i in range(0, 160, 32))
    try:
        pub = ECC.construct(curve="P-256", point_x=int.from_bytes(x, "big"), point_y=int.from_bytes(y, "big"))
        DSS.new(pub, "fips-186-3").verify(_Digest(h), r + s)
    except ValueError:
        return True, b""
    return True, ONE


class _Digest:
    """pycryptodome wants a hash object; the precompile is given the 32-byte digest itself."""
    oid = SHA256.new().oid
    digest_size = 32

    def __init__(self, value):
        self.value = value

    def digest(self):
        return self.value


def wallet_input(auth, client, sig):
    q = PHONE.pointQ
    return sha(auth + sha(client)) + sig + int(q.x).to_bytes(32, "big") + int(q.y).to_bytes(32, "big")


def wallet(assertion, wanted, check_challenge=True, read_output=True):
    auth, client, sig = assertion
    if check_challenge and json.loads(client)["challenge"] != b64url(wanted):
        return False
    ok, out = p256verify(wallet_input(auth, client, sig))
    if not read_output:
        return ok  # the bug: "the call succeeded" is not "the signature is valid"
    return ok and out == ONE


pay = payment(b"send 1 coin to bob")
good = phone_sign(pay)
assert wallet(good, pay)
# The bare payment hash is not what was signed.
assert p256verify(pay + good[2] + wallet_input(*good)[96:]) == (True, b"")
print(f"P256VERIFY input: {len(wallet_input(*good))} bytes; signed bytes: {len(good[0])} of authenticator data + 32 of client hash")
print("good assertion, right payment: paid")
print("the payment hash alone, same signature: verifier returns nothing")

junk = (good[0], good[1], bytes([1]) * 64)
ok, out = p256verify(wallet_input(*junk))
assert ok and out == b""
assert not wallet(junk, pay)
assert wallet(junk, pay, read_output=False)
print(f"junk signature: call succeeded={ok}, output bytes={len(out)}")
print("  wallet that reads the output: refused")
print("  wallet that only checks the call: PAID")

other = payment(b"send 100 coins to mallory")
assert not wallet(good, other)
assert wallet(good, other, check_challenge=False)
print("old assertion for another payment: refused; without the challenge check: PAID")
