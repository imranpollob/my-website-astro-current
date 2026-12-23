"""Sign a toy webhook with HMAC-SHA256, reject forgeries, and handle a repeated delivery.

The signed text is "<time>.<body>", as in Stripe's manual verification steps, and the receiver
refuses times more than five minutes old (Stripe's libraries' default tolerance).
The HMAC is checked against RFC 4231 test case 2. The secret and the events are toys.
"""
import hashlib
import hmac

TOLERANCE = 300


def mac(key: bytes, msg: bytes) -> str:
    return hmac.new(key, msg, hashlib.sha256).hexdigest()


assert mac(b"Jefe", b"what do ya want for nothing?") == \
    "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"
print("rfc4231 case2 ok")

SECRET = b"toy-shared-secret"
BODY = b'{"id":"evt_1","paid":5}'
T = 1_800_000_000


def sign(t: int, body: bytes, secret: bytes = SECRET) -> str:
    return mac(secret, str(t).encode() + b"." + body)


class Receiver:
    def __init__(self):
        self.seen, self.shipped = set(), 0

    def take(self, t, body, sig, now):
        if not hmac.compare_digest(sign(t, body), sig):
            return "bad signature"
        if now - t > TOLERANCE:
            return "too old"
        event = body.split(b'"')[3]
        if event in self.seen:
            return "duplicate"
        self.seen.add(event)
        self.shipped += 1
        return "shipped"


r = Receiver()
good = sign(T, BODY)
forged = BODY.replace(b'"paid":5', b'"paid":500')
assert r.take(T, forged, good, T + 1) == "bad signature"
assert r.take(T, BODY.replace(b"5", b"6"), good, T + 1) == "bad signature"  # one byte
assert r.take(T + 1, BODY, good, T + 1) == "bad signature"                  # time changed
assert r.take(T, forged, sign(T, forged, b"mallory-guess"), T + 1) == "bad signature"
assert r.shipped == 0
assert r.take(T, BODY, good, T + 1) == "shipped"
# Mallory records the real message and plays it again much later.
assert r.take(T, BODY, good, T + 3600) == "too old"

# The receiver's answer is lost, so the sender tries the same event again, signed with a new time.
later = sign(T + 60, BODY)
assert later != good
assert r.take(T + 60, BODY, later, T + 61) == "duplicate"
assert r.shipped == 1
print("body", BODY.decode())
print("sig", good[:8])
print("forged body", forged.decode())
print("forged expected", sign(T, forged)[:8])
assert sign(T, forged)[:8] != good[:8]
print("retry sig", later[:8])
print("shipped", r.shipped)
