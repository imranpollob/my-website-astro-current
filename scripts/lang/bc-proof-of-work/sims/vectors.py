"""Bitcoin's first block: one double hash of its header checks the work (values from chainparams.cpp)."""
from _pow import POW_LIMIT, dsha, from_compact, header, passes, shown, work

ROOT = bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]
TIME, BITS, NONCE = 1231006505, 0x1D00FFFF, 2083236893
HASH = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"

target = from_compact(BITS)
good = dsha(header(bytes(32), ROOT, TIME, BITS, NONCE))
assert shown(good) == HASH  # known-answer vector asserted by Bitcoin Core itself
assert passes(good, target)
next_nonce = dsha(header(bytes(32), ROOT, TIME, BITS, NONCE + 1))
assert not passes(next_nonce, target)
# 0x1d00ffff is the easiest target mainnet allows: powLimit cut down to the compact form.
assert target <= POW_LIMIT and target >> 208 == POW_LIMIT >> 208 == 0xFFFF
tries = work(target)
assert 4.29e9 < tries < 4.30e9  # "about four billion"
assert 2**32 == 4294967296 and tries > 2**32  # the nonce field alone is not always enough

print(f"genesis nonce {NONCE}")
print(f"genesis hash {shown(good)}")
print(f"genesis next {shown(next_nonce)}")
print(f"genesis target {target:064x}")
print(f"difficulty one tries {tries}")
