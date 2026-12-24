"""Known-answer checks: the library calls the other sims use must match published vectors."""
from Crypto.Cipher import AES, ChaCha20_Poly1305

from _vectors import CHACHA, CTR, GCM_BAD, GCM_OK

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

v = CHACHA
c = ChaCha20_Poly1305.new(key=h(v["Key"]), nonce=h(v["Nonce"]))
c.update(h(v["AAD"]))
ct, tag = c.encrypt_and_digest(h(v["PT"]))
assert ct == h(v["CT"]) and tag == h(v["Tag"])
assert len(h(v["Nonce"])) == 12 and len(tag) == 16
print("ChaCha20-Poly1305 RFC 8439 vector: ciphertext and tag match, 12 byte nonce, 16 byte tag")

v = CTR
c = AES.new(h(v["Key"]), AES.MODE_CTR, nonce=b"", initial_value=h(v["Counter"]))
assert c.encrypt(h(v["PT"])) == h(v["CT"])
print("AES-CTR SP 800-38A vector: ciphertext matches")
