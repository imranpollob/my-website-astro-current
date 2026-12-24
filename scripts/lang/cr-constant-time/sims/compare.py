"""Early exit leaks: steps grow with the number of right bytes, and Mallory builds a tag byte by byte."""
import hashlib
import hmac

from _signer import FORGED, TAG_LEN, Signer, early_exit, recover, tag_of

# RFC 4231 section 4.3 (test case 2): the HMAC-SHA-256 used for the tags matches the published value.
assert hmac.new(b"Jefe", b"what do ya want for nothing?", hashlib.sha256).hexdigest() == \
    "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"

tag = tag_of(FORGED)
assert len(tag) == TAG_LEN == 32
print("tag the signer expects for the forged request:", tag.hex()[:16], "...")


def guess_with(k):
    """A guess whose first k bytes are right and whose next byte is wrong."""
    wrong = bytes([tag[k] ^ 0xFF]) if k < TAG_LEN else b""
    return (tag[:k] + wrong + bytes(TAG_LEN))[:TAG_LEN]


for k in range(4):
    ok, steps = early_exit(tag, guess_with(k))
    assert not ok and steps == k + 1
    print(f"right bytes {k}: the compare looks at {steps} byte(s)")
# The last byte: right or wrong, the compare looks at all 32. Only the answer differs.
almost = tag[:31] + bytes([tag[31] ^ 1])
assert early_exit(tag, almost) == (False, 32) and early_exit(tag, tag) == (True, 32)
print("last byte: wrong or right, 32 bytes looked at")

signer = Signer()
found, tries, per_byte = recover(signer, FORGED)
assert found == tag and signer.paid == [FORGED] and signer.last_nonce == 1002
assert len(per_byte) == TAG_LEN and max(per_byte) <= 256 and tries == sum(per_byte)
assert tries <= TAG_LEN * 256 == 8192
assert 3000 < tries < 5000
print(f"tag recovered with {tries} requests (at most {TAG_LEN * 256}), then the signer signs")
print("first bytes: value", " ".join(f"{b:02x}" for b in found[:4]), "after tries", per_byte[:4])
# Guessing the whole tag at once: 2^256 possibilities.
assert 2 ** (8 * TAG_LEN) == 2 ** 256 and len(str(2 ** 256)) == 78
print("all 32 bytes at once: 2^256 possibilities, a number with", len(str(2 ** 256)), "digits")
