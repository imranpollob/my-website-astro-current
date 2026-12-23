"""BIP-39: entropy and checksum to words, words to seed. Checked against Trezor's vectors.json."""
import hashlib
import json

import _hd

vectors = json.load(open("trezor-vectors.json"))["english"]
for ent_hex, words, seed_hex, xprv in vectors:
    assert _hd.mnemonic(bytes.fromhex(ent_hex)) == words
    assert _hd.seed(words, "TREZOR").hex() == seed_hex
    assert _hd.master(bytes.fromhex(seed_hex)).serialize() == xprv
    assert _hd.valid(words)
print(f"trezor vectors passed: {len(vectors)}")

# the lengths BIP-39 allows
for ent in (128, 160, 192, 224, 256):
    e, c = _hd.bits_of(bytes(ent // 8))
    assert len(c) == ent // 32 and (ent + len(c)) % 11 == 0
    print(f"{ent} random bits + {len(c)} check bits = {ent + len(c)} = {(ent + len(c)) // 11} words")
assert len(_hd.WORDS) == 2**11
assert _hd.WORDS == sorted(_hd.WORDS)

# the example on the cards: a published vector, never to be used for real coins
ENTROPY = "9e885d952ad362caeb4efe34a8e91bd2"
ent, cs = _hd.bits_of(bytes.fromhex(ENTROPY))
grp = _hd.groups(bytes.fromhex(ENTROPY))
words = _hd.mnemonic(bytes.fromhex(ENTROPY)).split()
assert len(ent) == 128 and len(cs) == 4 and len(grp) == 12
assert grp[-1][-4:] == cs and grp[-1][:7] == ent[-7:]
assert [ENTROPY, " ".join(words)] in [v[:2] for v in vectors]
print("entropy", ENTROPY)
print("sha256 of entropy starts", hashlib.sha256(bytes.fromhex(ENTROPY)).hexdigest()[:4])
print("checksum bits", cs)
for i, (g, w) in enumerate(zip(grp, words), 1):
    print(f"word {i:2}: {g} = {int(g, 2):4} = {w}")
print("seed bytes", len(_hd.seed(" ".join(words))))
