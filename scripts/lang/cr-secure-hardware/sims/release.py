"""Toy key release: the vault locks the data key to the public key inside a matching report."""
import random

from _box import APPROVED, EDITED, Vault, enclave_keypair, measure, open_released, report

r = random.Random(7)
data_key = r.randbytes(32)
vault = Vault(data_key, measure(APPROVED))

good = enclave_keypair(1)
nonce = r.randbytes(16)
sealed = vault.release(report(APPROVED, nonce, good.public_key().export_key(format="DER")), nonce)
assert sealed is not None and data_key not in sealed
assert open_released(good, sealed) == data_key
print("approved box: data key released, locked; only the box opens it")

# The server in the middle has its own key pair and cannot open what it carries.
server = enclave_keypair(2)
try:
    open_released(server, sealed)
    raise AssertionError("server opened the data key")
except ValueError:
    print("server in between: cannot open it")

nonce2 = r.randbytes(16)
assert vault.release(report(EDITED, nonce2, server.public_key().export_key(format="DER")), nonce2) is None
print("edited copy: vault refuses")
