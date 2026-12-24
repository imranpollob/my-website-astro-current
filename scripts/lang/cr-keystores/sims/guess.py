"""A toy guessing walk on a toy keystore (n = 2 to the 12): every guess pays the whole KDF."""
import random

import _keystore as K

rng = random.Random(7)
params = {"n": 4096, "r": 8, "p": 1, "dklen": 32, "salt": rng.randbytes(32).hex()}
file = K.seal(rng.randbytes(32), "sunshine", "scrypt", params, rng.randbytes(16))
stored = file["crypto"]["mac"]
tries = 0
for guess in ["123456", "password", "qwerty", "sunshine"]:
    opened, s = K.open_(file, guess)
    tries += 1
    print(f"guess {tries}: {guess}: mac {s['mac'].hex()[:4]} vs {stored[:4]}: {'match' if opened else 'no'}")
    if opened:
        break
assert tries == 4 and opened is not None
