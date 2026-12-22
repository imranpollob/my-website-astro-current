"""One character changed: how many of the 256 output bits flip."""
from _hashing import *

assert sum(a != b for a, b in zip(MSG_A, MSG_B)) == 1 and len(MSG_A) == len(MSG_B)
assert sha256_hex(MSG_A) == sha256_hex(MSG_A)  # same input, same output
flipped = diff_bits(sha256(MSG_A.encode()), sha256(MSG_B.encode()))
mean = average_diff()
assert 100 < len(flipped) < 156
assert 125 < mean < 131  # about half of 256
print(f"{MSG_A!r}: {sha256_hex(MSG_A)}")
print(f"{MSG_B!r}: {sha256_hex(MSG_B)}")
print("bits flipped:", len(flipped), "of 256")
print(f"average over 1000 one-character changes: {mean:.1f}")
