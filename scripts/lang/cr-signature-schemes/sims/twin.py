"""An ECDSA signature has a second valid form, made without the key."""
import _wallet as W

vrs = W.eth_sign()
other = W.twin(vrs)
a, b = W.eth_bytes(vrs), W.eth_bytes(other)
assert a != b and W.ecdsa_derived() != b
assert W.eth_recover(vrs) == W.eth_recover(other) == W.eth_address()   # both name the same signer
low, high = sorted([vrs[2], other[2]])
assert low <= W.N // 2 < high                                           # exactly one is the "low" one
assert vrs[2] == low and other[2] == high                               # the original is low, the twin is rejected
# A toy transaction id that hashes the signature too: the twin changes it.
ids = [W.keccak256(W.MESSAGE + x)[:4].hex() for x in (a, b)]
assert ids[0] != ids[1]
# pycryptodome accepts (r, n - s) for its own signature as well.
sig = W.ecdsa_derived()
flipped = sig[:32] + (W.N - int.from_bytes(sig[32:], "big")).to_bytes(32, "big")
assert flipped != sig and W.ecdsa_ok(flipped)
# Schnorr (BIP-340): negating s does not give a second signature.
s = W.schnorr_sign(bytes(32))
s_neg = s[:32] + (W.N - int.from_bytes(s[32:], "big")).to_bytes(32, "big")
assert W.schnorr_ok(s) and not W.schnorr_ok(s_neg)

print("signature s", format(vrs[2], "064x")[:8], "v", vrs[0])
print("twin      s", format(other[2], "064x")[:8], "v", other[0])
print("same r", format(vrs[1], "064x")[:8], "same signer", W.eth_address()[:10])
print("toy tx ids", ids[0], ids[1])
