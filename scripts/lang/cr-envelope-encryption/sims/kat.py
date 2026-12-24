"""Known-answer checks: the AES-GCM call the toy vault uses must match NIST's published vectors."""
from Crypto.Cipher import AES

from _vectors import GCM_BAD, GCM_OK

h = bytes.fromhex

v = GCM_OK
c = AES.new(h(v["Key"]), AES.MODE_GCM, nonce=h(v["IV"]), mac_len=16)
c.update(h(v["AAD"]))
ct, tag = c.encrypt_and_digest(h(v["PT"]))
assert ct == h(v["CT"]) and tag == h(v["Tag"])
print("GCM encrypt vector: ciphertext and tag match")

v = GCM_BAD
c = AES.new(h(v["Key"]), AES.MODE_GCM, nonce=h(v["IV"]), mac_len=16)
c.update(h(v["AAD"]))
try:
    c.decrypt_and_verify(h(v["CT"]), h(v["Tag"]))
    raise AssertionError("a FAIL vector opened")
except ValueError:
    print("GCM decrypt FAIL vector: rejected")
