"""The constant-time compare gives the same count for every guess, so there is nothing to climb."""
import hmac

from _signer import FORGED, TAG_LEN, Signer, constant_time, tag_of

tag = tag_of(FORGED)
counts = set()
for k in range(TAG_LEN):
    guess = (tag[:k] + bytes([tag[k] ^ 0xFF]) + bytes(TAG_LEN))[:TAG_LEN]
    ok, steps = constant_time(tag, guess)
    assert not ok and not hmac.compare_digest(tag, guess)
    counts.add(steps)
ok, steps = constant_time(tag, tag)
assert ok and hmac.compare_digest(tag, tag)
counts.add(steps)
assert counts == {32}
print("right bytes 0 to 32: the compare looks at", sorted(counts), "bytes every time")

signer = Signer(compare=constant_time)
seen = set()
for v in range(256):                     # Mallory tries every value for byte 1
    status, steps = signer.handle(FORGED, bytes([v]) + bytes(TAG_LEN - 1))
    assert status == "bad tag"
    seen.add(steps)
assert seen == {32} and signer.paid == []
print("the same attack: all 256 values for byte 1 look alike; nothing to keep")
