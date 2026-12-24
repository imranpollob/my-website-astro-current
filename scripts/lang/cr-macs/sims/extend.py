"""Length extension on the naive tag SHA-256(secret + body), and the same move failing against HMAC.

A toy, labelled: our own parser takes the last value of a field, and ignores junk after a number.
"""
import hashlib
import random

from _exchange import NONCE, PATH, SECRET, Exchange, body, fields, naive_sign, sign
from _sha256 import extend, sha256

# First, the plain Python SHA-256 must agree with hashlib.
rng = random.Random(7)
for _ in range(400):                        # covers every padding case up to three blocks
    m = rng.randbytes(rng.randrange(0, 200))
    assert sha256(m) == hashlib.sha256(m).digest()
print("plain SHA-256 matches hashlib on 400 random inputs")

good = body(NONCE)
tag = naive_sign(SECRET, PATH, good)
naive = Exchange(scheme=naive_sign)
assert naive.handle(good, tag) == "ok"

# Mallory knows the request, its tag, and the secret's length. Not the secret.
suffix = b"&nonce=1002&amount=100"
glue, new_tag = extend(tag, 32 + len(good), suffix)
forged = good + glue + suffix
assert new_tag == hashlib.sha256(SECRET + forged).digest()      # the tag the server will compute
assert naive.handle(forged, new_tag) == "ok"
assert naive.paid == [("bob", 1), ("bob", 100)] and naive.last_nonce == 1002
assert fields(forged)["amount"] == b"100"
print(f"original tag {tag.hex()[:12]}, forged tag {new_tag.hex()[:12]}")
print(f"added: {len(glue)} padding bytes, then {suffix.decode()}")
print("naive server: accepts the longer request and pays 100, the number check passes too")

# The same move against HMAC: Mallory has no way to continue the outer hash.
safe = Exchange()
real = sign(SECRET, PATH, good)
assert safe.handle(good, real) == "ok"
for guess in (real, extend(real[:32], 64 + len(good), suffix)[1] + real[32:]):
    assert safe.handle(forged, guess) == "bad tag"
assert safe.paid == [("bob", 1)]
print("HMAC server: rejects the longer request")
