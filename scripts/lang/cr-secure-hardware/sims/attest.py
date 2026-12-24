"""Toy attestation: the hardware signs (program hash, checker's fresh number, box public key)."""
import random

from _box import APPROVED, BUGGY, EDITED, LIMIT, MALLORY, Box, measure, report, verify

r = random.Random(7)
box = Box(APPROVED)
expected = measure(APPROVED)
old_nonce, nonce = r.randbytes(16), r.randbytes(16)

assert verify(report(APPROVED, nonce, box.public), expected, nonce) == "trusted"
print("approved program, fresh report: trusted")
assert measure(EDITED) != expected
assert verify(report(EDITED, nonce, box.public), expected, nonce) == "wrong program"
print("edited program: wrong program")
assert verify(report(APPROVED, old_nonce, box.public), expected, nonce) == "old report"
print("replayed report: old report")
assert verify(report(APPROVED, nonce, box.public, signed_by=MALLORY), expected, nonce) == "not signed by the hardware"
print("report signed by mallory: not signed by the hardware")
# If the hardware signing key itself is stolen, a forged report passes.
assert verify(report(APPROVED, nonce, MALLORY.public_key().export_key(format="raw")), expected, nonce) == "trusted"
print("forged report with a stolen hardware key: trusted")
# Attestation says which program, not that it is right.
assert verify(report(BUGGY, nonce, box.public), measure(BUGGY), nonce) == "trusted"
print("approved program with a bug: trusted")

changed = APPROVED.replace(f"LIMIT = {LIMIT}", f"LIMIT = {LIMIT + 1}")
assert changed != APPROVED and measure(changed) != expected
print("hash approved:", expected.hex()[:8])
print("hash one digit changed:", measure(changed).hex()[:8])
print("hash edited copy:", measure(EDITED).hex()[:8])
