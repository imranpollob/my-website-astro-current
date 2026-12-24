"""The published keystore test vectors, a wrong password, and an edit to the iv that the MAC misses."""
import copy

import _keystore as K
import _vectors as V

secret = bytes.fromhex(V.SECRET_AS_PRINTED.rjust(64, "0"))

for name, file in (("pbkdf2", V.PBKDF2_FILE), ("scrypt", V.SCRYPT_FILE)):
    c = file["crypto"]
    opened, s = K.open_(file, V.PASSWORD)
    dk = s["dk"]
    assert len(dk) == 32 and s["mac"].hex() == c["mac"]
    assert opened == secret
    assert K.address_of(opened).hex() == V.ADDRESS
    again = K.seal(secret, V.PASSWORD, c["kdf"], c["kdfparams"], bytes.fromhex(c["cipherparams"]["iv"]))
    assert again["crypto"]["ciphertext"] == c["ciphertext"] and again["crypto"]["mac"] == c["mac"]
    print(f"{name}: MAC, secret and address match the published vector; re-sealing gives the same file")

# The PBKDF2 vector also publishes every intermediate value.
want = V.PBKDF2_STEPS
dk = K.open_(V.PBKDF2_FILE, V.PASSWORD)[1]["dk"]
ct = bytes.fromhex(V.PBKDF2_FILE["crypto"]["ciphertext"])
assert dk.hex() == want["Derived key"] and dk[:16].hex() == want["Cipher key"]
assert (dk[16:] + ct).hex() == want["MAC Body"] and K.mac_of(dk, ct).hex() == want["MAC"]
print("pbkdf2: derived key, cipher key, MAC body and MAC all match")

f = V.SCRYPT_FILE
good = K.open_(f, V.PASSWORD)[1]
print(f"scrypt n={f['crypto']['kdfparams']['n']} r={f['crypto']['kdfparams']['r']} p={f['crypto']['kdfparams']['p']}")
print(f"right password: derived key {good['dk'].hex()[:8]} cipher key half {good['dk'][:16].hex()[:8]} mac half {good['dk'][16:].hex()[:8]}")
print(f"ciphertext {f['crypto']['ciphertext'][:8]} stored mac {f['crypto']['mac'][:8]} computed {good['mac'].hex()[:8]}")
print(f"private key {secret.hex()[:8]} address {V.ADDRESS[:8]}")
print(f"file salt {f['crypto']['kdfparams']['salt'][:6]} iv {f['crypto']['cipherparams']['iv'][:6]}")

WRONG = "testpassword1"
opened, bad = K.open_(f, WRONG)
assert opened is None and bad["mac"] != bad["stored"] and bad["dk"] != good["dk"]
print(f"wrong password {WRONG!r}: derived key {bad['dk'].hex()[:8]} computed mac {bad['mac'].hex()[:8]}, stored {bad['stored'].hex()[:8]}: rejected before decrypting")

# Edit one bit of the iv. The MAC covers the ciphertext only, so it still matches.
edited = copy.deepcopy(f)
iv = bytearray.fromhex(edited["crypto"]["cipherparams"]["iv"])
iv[0] ^= 1
edited["crypto"]["cipherparams"]["iv"] = iv.hex()
opened, s = K.open_(edited, V.PASSWORD)
assert opened is not None and s["mac"] == s["stored"] and opened != secret
assert K.address_of(opened) != K.address_of(secret)
changed = sum(bin(a ^ b).count("1") for a, b in zip(opened, secret))
print(f"iv first byte {f['crypto']['cipherparams']['iv'][:2]} -> {edited['crypto']['cipherparams']['iv'][:2]}: MAC still matches")
print(f"key opens with no error: {secret.hex()[:8]} -> {opened.hex()[:8]}, {changed} of 256 bits differ")
print(f"address {K.address_of(secret).hex()[:8]} -> {K.address_of(opened).hex()[:8]}: a check against the wanted address catches it")

# The address check is what geth does in GetKey.
assert K.address_of(opened).hex() != V.ADDRESS
