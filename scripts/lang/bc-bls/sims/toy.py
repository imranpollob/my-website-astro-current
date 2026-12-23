"""TOY numbers for the pictures: clock arithmetic mod 101, not a secure scheme.

Public key = secret x G, signature = secret x H (H stands for the message as a point). The toy
"pairing" is plain multiplication mod 101, which is bilinear, so e(signature, G) = e(key, H).
Anyone can divide here to recover a secret. On BLS12-381 nobody can.
"""
P, G, H = 101, 7, 23


def pk(s):
    return s * G % P


def sign(s, point=H):
    return s * point % P


def e(a, b):
    return a * b % P


def check(key, sig, point=H):
    return e(sig, G) == e(key, point)


print(f"toy modulus {P} fixed {G} message {H}")

# why adding works
secrets = {"V1": 13, "V2": 20, "V3": 31}
for n, s in secrets.items():
    print(f"signer {n} secret {s} key {pk(s)} sig {sign(s)}")
    assert check(pk(s), sign(s))
total = sum(secrets.values()) % P
key_sum = sum(pk(s) for s in secrets.values()) % P
sig_sum = sum(sign(s) for s in secrets.values()) % P
assert key_sum == pk(total) and sig_sum == sign(total) and check(key_sum, sig_sum)
print(f"sum secret {total} key {key_sum} sig {sig_sum}")
print(f"scale left {e(sig_sum, G)} right {e(key_sum, H)}")
# leaving one key out breaks the balance
assert not check((key_sum - pk(31)) % P, sig_sum)

# rogue key (toy): Mallory announces own-key minus Bob's key
bob, beta = 13, 5
rogue = (pk(beta) - pk(bob)) % P
both = (pk(bob) + rogue) % P
forged = sign(beta)  # Mallory alone
assert both == pk(beta) and check(both, forged)
assert not check(pk(bob), forged) and not check(rogue, forged)
print(f"rogue bob {pk(bob)} own {pk(beta)} announced {rogue} sum {both} forged {forged}")
print(f"rogue-scale left {e(forged, G)} right {e(both, H)}")


# proof of possession (toy): sign your own key, on a separate point
def key_point(k):
    return (3 * k + 2) % P


def proof_ok(k, proof):
    return check(k, proof, key_point(k))


assert proof_ok(pk(bob), sign(bob, key_point(pk(bob))))
# the secret behind the rogue key is beta - bob, which Mallory does not know
assert rogue == pk((beta - bob) % P)
assert not proof_ok(rogue, sign(beta, key_point(rogue)))
print("proof bob=pass rogue-with-own-secret=fail")
