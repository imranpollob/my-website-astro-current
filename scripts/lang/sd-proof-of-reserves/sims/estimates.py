"""Made-up sizes for a big exchange."""
import math

CUSTOMERS = 10_000_000
HASH_BYTES, AMOUNT_BYTES = 32, 16
LINE = HASH_BYTES + AMOUNT_BYTES
list_bytes = CUSTOMERS * LINE
levels = math.ceil(math.log2(CUSTOMERS))
proof_bytes = levels * LINE

assert LINE == 48 and list_bytes == 480_000_000
assert levels == 24 and 2 ** 23 < CUSTOMERS <= 2 ** 24
assert proof_bytes == 1152            # "about one kilobyte"

print(f"customers {CUSTOMERS}")
print(f"bytes per line {LINE}")
print(f"full list bytes {list_bytes}")
print(f"levels {levels}")
print(f"proof bytes {proof_bytes}")
