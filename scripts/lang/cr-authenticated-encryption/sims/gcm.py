"""Authenticated encryption: the same edit, and every other single bit change, is rejected."""
from Crypto.Cipher import AES

from _backup import KEY, NONCE, RECORD, flip, mallory_edit, open_, seal

aad = b"backup"
cipher, tag = seal(RECORD, NONCE, aad)
assert len(tag) == 16 and len(NONCE) == 12
assert open_(cipher, tag, NONCE, aad) == RECORD
assert open_(mallory_edit(cipher), tag, NONCE, aad) is None
print("clean file opens; Mallory's edit: rejected")

# the tag the edited bytes would need (only the key holder can make it) differs from the stored one
opened = bytes(a ^ b for a, b in zip(RECORD, bytes(x ^ y for x, y in zip(cipher, mallory_edit(cipher)))))
need_cipher, need_tag = seal(opened, NONCE, aad)
assert need_cipher == mallory_edit(cipher) and need_tag != tag
print("tag stored with the file and tag the edited bytes need are different")

checked = 0
for name, value in (("cipher", cipher), ("tag", tag), ("aad", aad), ("nonce", NONCE)):
    for pos in range(len(value)):
        for bit in range(8):
            bad = flip(value, pos, 1 << bit)
            args = dict(cipher=cipher, tag=tag, nonce=NONCE, aad=aad)
            args[name] = bad
            assert open_(**args) is None, (name, pos, bit)
            checked += 1
print("rejected", checked, "of", checked, "single bit changes to ciphertext, tag, bound data or nonce")

# Why "check first": a piece by piece interface returns edited bytes before the tag is checked.
c = AES.new(KEY, AES.MODE_GCM, nonce=NONCE, mac_len=16)
c.update(aad)
early = c.decrypt(mallory_edit(cipher))
assert early.startswith(b"wallet=3")
try:
    c.verify(tag)
    raise AssertionError("edited file verified")
except ValueError:
    print("decrypt() handed out the edited bytes; verify() failed afterwards")
