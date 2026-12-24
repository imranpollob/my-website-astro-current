"""Same password, two salts: two unrelated keys (toy work factor, n = 2 to the 12)."""
import random

import _keystore as K

rng = random.Random(7)
keys = []
for name in ("Alice", "Bob"):
    params = {"n": 4096, "r": 8, "p": 1, "dklen": 32, "salt": rng.randbytes(32).hex()}
    dk = K.derive("sunshine", "scrypt", params)
    keys.append(dk)
    print(f"{name}: password sunshine, salt {params['salt'][:8]} -> key {dk.hex()[:8]}")
assert keys[0] != keys[1]
again = K.derive("sunshine", "scrypt", params)
assert again == keys[1]
print("same password, same salt: same key again. Other salt: other key.")
