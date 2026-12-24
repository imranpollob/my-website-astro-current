"""Known-answer tests: HMAC against RFC 4231, the RFC 2104 two-hash formula, and Kraken's worked example."""
import base64
import hashlib
import hmac

from _exchange import two_hashes
from _vectors import KRAKEN, RFC4231

# RFC 4231, cases 1 to 7. Case 5 publishes a tag truncated to 128 bits.
for i, (key, data, want256, want512) in enumerate(RFC4231, 1):
    key, data = bytes.fromhex(key), bytes.fromhex(data)
    for h, want in ((hashlib.sha256, want256), (hashlib.sha512, want512)):
        got = hmac.new(key, data, h).hexdigest()
        assert got[: len(want)] == want, (i, h().name)
        assert len(want) == (32 if i == 5 else h().digest_size * 2), (i, len(want))
print(f"RFC 4231: {len(RFC4231)} cases match, HMAC-SHA-256 and HMAC-SHA-512")


# RFC 2104: H(K xor opad, H(K xor ipad, text)). Written out in _exchange.py to check the card's picture.
for key, data, _, _ in RFC4231:
    key, data = bytes.fromhex(key), bytes.fromhex(data)
    assert two_hashes(key, data)[1] == hmac.new(key, data, hashlib.sha256).digest()
print("RFC 2104: two keyed hashes, inner then outer, give the same tags")

# Kraken's documented example: HMAC-SHA512(base64-decoded secret, path + SHA-256(nonce + body)).
v = KRAKEN
message = v["path"].encode() + hashlib.sha256((v["nonce"] + v["body"]).encode()).digest()
got = base64.b64encode(hmac.new(base64.b64decode(v["secret"]), message, hashlib.sha512).digest()).decode()
assert got == v["sign"], got
print("Kraken docs example: our shape reproduces the published API-Sign")
