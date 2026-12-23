"""A liquidity network as a hash-locked swap (toy): nothing is minted, and the provider's stock is the limit."""
import hashlib

SECRET = "open sesame"
LOCK = hashlib.sha256(SECRET.encode()).hexdigest()


def claim(secret, lock):
    return hashlib.sha256(secret.encode()).hexdigest() == lock


home = {"Alice": 5, "Carol": 0}
far = {"Alice": 0, "Carol": 10}
total = sum(home.values()), sum(far.values())
pay, fee = 5, 1
out = pay - fee
assert far["Carol"] >= out
# Alice locks at home, Carol locks on the far side with the same hash lock
home["Alice"] -= pay
far["Carol"] -= out
assert not claim("wrong", LOCK)
assert claim(SECRET, LOCK)  # Alice claims on the far chain and so shows the secret
far["Alice"] += out
assert claim(SECRET, LOCK)  # Carol uses the same secret at home
home["Carol"] += pay
assert (sum(home.values()), sum(far.values())) == total  # nothing minted or burned
print(f"alice_pays {pay} alice_gets {out} fee {fee} lock {LOCK[:4]}")
print(f"carol_far_stock {far['Carol']}")
request = far["Carol"] + 1
print(f"request {request} {'filled' if request <= far['Carol'] else 'refused'}")
