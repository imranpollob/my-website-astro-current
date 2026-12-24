"""Toy curve: two Schnorr signers can add their halves; separate signatures and ECDSA halves cannot."""
import _toy as T

# The arithmetic is on the toy curve: 30 points plus zero, and G generates all of them.
assert T.mul(T.N - 1) is not None and T.add(T.mul(T.N - 1), T.G) is None

j = T.joint()
assert j["key"] == T.mul(T.A_KEY + T.B_KEY) and j["r"] == T.mul(T.A_NONCE + T.B_NONCE)
assert T.schnorr_ok(j["sa"], j["ra"], j["pa"], j["e"]) and T.schnorr_ok(j["sb"], j["rb"], j["pb"], j["e"])
assert T.schnorr_ok(j["s"], j["r"], j["key"], j["e"])          # one ordinary signature under the summed key

a = T.apart()
assert T.schnorr_ok(a["sa"], j["ra"], j["pa"], a["ea"]) and T.schnorr_ok(a["sb"], j["rb"], j["pb"], a["eb"])
assert len({a["ea"], a["eb"], j["e"]}) == 3                    # three different challenges
assert not T.schnorr_ok(a["s"], j["r"], j["key"], j["e"])      # so the plain sum is not a signature

c = T.ecdsa_joint()
assert c["sum"] != c["real"] and c["r"] != 0 and c["real"] != 0
assert T.ecdsa_ok(c["real"], c["r"], c["z"], j["key"]) and not T.ecdsa_ok(c["sum"], c["r"], c["z"], j["key"])

print("toy keys", T.A_KEY, T.B_KEY, "public", j["pa"], j["pb"], "sum", j["key"])
print("toy nonces", T.A_NONCE, T.B_NONCE, "points", j["ra"], j["rb"], "sum", j["r"])
print("together: e", j["e"], "halves", j["sa"], j["sb"], "sum", j["s"], "-> valid")
print("apart:    e", a["ea"], a["eb"], "halves", a["sa"], a["sb"], "sum", a["s"], "-> invalid")
print("ecdsa:    z", c["z"], "r", c["r"], "halves", c["sa"], c["sb"], "sum", c["sum"], "real", c["real"])
