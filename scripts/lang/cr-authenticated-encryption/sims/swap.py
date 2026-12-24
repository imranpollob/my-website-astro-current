"""Whole files swapped or replayed. The tag alone accepts them; binding the id stops the swap."""
from _backup import (NONCE, NONCE2, NONCE3, SHARE2, SHARE2_NEW, SHARE3, backup, open_, restore,
                     seal, wallet_aad)

# No bound data: each file carries only a locked share and its own tag.
file2 = (*seal(SHARE2, NONCE), NONCE)
file3 = (*seal(SHARE3, NONCE2), NONCE2)
assert open_(*file2) == SHARE2 and open_(*file3) == SHARE3
assert open_(*file3) == SHARE3   # the restore for wallet 2 is handed wallet 3's file
print("no bound id: wallet 3's file in wallet 2's place opens, with the wrong share")

a = backup(2, SHARE2, NONCE)
b = backup(3, SHARE3, NONCE2)
assert restore(a, 2) == SHARE2 and restore(b, 3) == SHARE3
assert restore(b, 2) is None and restore(a, 3) is None
print("bound id from the request: swapped files rejected both ways")

# What the restore for wallet 2 would need for wallet 3's locked share: not the stored tag.
need_cipher, need_tag = seal(SHARE3, NONCE2, wallet_aad(2))
assert need_cipher == b["cipher"] and need_tag != b["tag"]

# The trap: feeding the file's own id back in accepts the swap.
assert open_(b["cipher"], b["tag"], b["nonce"], wallet_aad(b["wallet"])) == SHARE3
print("id read from the file: the swapped file passes")

# A tag has no clock: an older file of the same wallet still passes.
old = backup(2, SHARE2, NONCE)
new = backup(2, SHARE2_NEW, NONCE3)
assert restore(new, 2) == SHARE2_NEW and restore(old, 2) == SHARE2
print("an old file of wallet 2 still opens")

# Binding a version too, with the current version kept elsewhere, rejects the old file.
current = 2
old = backup(2, SHARE2, NONCE, version=1)
new = backup(2, SHARE2_NEW, NONCE3, version=current)
assert restore(new, 2, current) == SHARE2_NEW and restore(old, 2, current) is None
print("version bound and checked against a record kept elsewhere: old file rejected")
