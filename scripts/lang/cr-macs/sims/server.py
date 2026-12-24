"""The toy exchange: a good request, a tampered one, replays, the order of checks, and the walk."""
import hashlib
import hmac

from _exchange import NONCE, PATH, SECRET, Exchange, body, sign

good = body(NONCE)
tag = sign(SECRET, PATH, good)
print(f"request: {good.decode()}  tag {tag.hex()[:12]}")

ex = Exchange()
# Changed on the way: amount 1 becomes 100, the tag is kept.
edited = body(NONCE, amount=100)
assert ex.handle(edited, tag) == "bad tag" and ex.paid == []
print(f"amount 100 with the old tag: bad tag (the server computes {sign(SECRET, PATH, edited).hex()[:12]})")
# Changing where it goes, or which path it is sent to, also breaks the tag.
assert ex.handle(body(NONCE, to="mallory"), tag) == "bad tag"
assert ex.handle(good, tag, path=b"/close-account") == "bad tag"
# Without the secret, a tag made with another key is refused.
assert ex.handle(edited, sign(b"mallory's guess", PATH, edited)) == "bad tag"

# The real request, once.
assert ex.handle(good, tag) == "ok" and ex.paid == [("bob", 1)] and ex.last_nonce == 1001

# An exact copy passes the tag check. Without a number rule it pays again.
assert hmac.compare_digest(sign(SECRET, PATH, good), tag)
assert ex.handle(good, tag) == "old nonce" and ex.paid == [("bob", 1)]
print("exact copy: tag still matches, refused by the number")


class NoNonce(Exchange):
    def handle(self, data, tag, path=PATH):
        self.last_nonce = -1
        return super().handle(data, tag, path)


twice = NoNonce()
assert twice.handle(good, tag) == "ok"                       # Alice's own request
for _ in range(2):                                           # then two copies
    assert twice.handle(good, tag) == "ok"
assert twice.paid == [("bob", 1)] * 3
print("without the number rule: one request and two copies pay three times")

# Raising the number on a copy breaks the tag, because the number is inside it.
bumped = body(1002)
assert ex.handle(bumped, tag) == "bad tag" and ex.paid == [("bob", 1)] and ex.last_nonce == 1001
print("copy with the number raised: bad tag")

# Two honest requests arriving out of order: the lower number is refused.
late = Exchange()
first, second = body(1001), body(1002)
assert late.handle(second, sign(SECRET, PATH, second)) == "ok"
assert late.handle(first, sign(SECRET, PATH, first)) == "old nonce"
print("1002 arrives before 1001: 1001 is refused")

# Check the tag first. In the wrong order, junk with a huge number locks Alice out.
junk = body(9_999_999)
wrong = Exchange(nonce_first=True)
assert wrong.handle(junk, b"\x00" * 64) == "bad tag"
assert wrong.handle(good, tag) == "old nonce" and wrong.paid == []
right = Exchange()
assert right.handle(junk, b"\x00" * 64) == "bad tag"
assert right.handle(good, tag) == "ok"
print("number recorded before the tag check: one junk request locks Alice out")

# A tag is made with a shared secret, so the exchange can make the very same tag itself.
forged_by_server = sign(SECRET, PATH, body(1002, to="exchange", amount=100))
assert Exchange(last_nonce=1001).handle(body(1002, to="exchange", amount=100), forged_by_server) == "ok"
print("the server holds the secret, so it can make a valid tag for any request")

# The general idea card: a message and its HMAC-SHA-256 tag under Alice and Bob's secret.
a = hmac.new(SECRET, b"send 1 coin", hashlib.sha256).hexdigest()
b = hmac.new(SECRET, b"send 100 coins", hashlib.sha256).hexdigest()
assert a != b
print(f"send 1 coin    -> {a[:8]}")
print(f"send 100 coins -> {b[:8]}")
