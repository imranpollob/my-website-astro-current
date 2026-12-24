"""One key, one nonce, two messages: the stream repeats. (Only the leak, no forgery.)"""
from _backup import NONCE, NONCE2, SHARE2, SHARE3, seal

c1, _ = seal(SHARE2, NONCE)
c2, _ = seal(SHARE3, NONCE)   # the mistake: same nonce again
xor = lambda x, y: bytes(i ^ j for i, j in zip(x, y))
assert xor(c1, c2) == xor(SHARE2, SHARE3)
assert xor(xor(c1, c2), SHARE2) == SHARE3   # knowing one message gives the other
print("same nonce: locked1 XOR locked2 equals message1 XOR message2")

c3, _ = seal(SHARE3, NONCE2)
assert xor(c1, c3) != xor(SHARE2, SHARE3)
print("different nonces: the combination shows nothing of the kind")
