"""Bob's swap lands first, after Alice's quote. Does Alice's swap still go through?"""
from _pools import UNIT, DIRECT, amount_out, best_route, near

_, quote, share, chosen = best_route(100 * UNIT)
minimum = quote * 9950 // 10_000


def alice_after(bob):
    """Bob buys silver in the big pool first; Alice keeps the split she was quoted."""
    total = 0
    for name, (rin, rout) in DIRECT.items():
        if name == "big":
            out = amount_out(bob, rin, rout)
            rin, rout = rin + bob, rout - out
        total += amount_out(share[name], rin, rout)
    return total


print("quote", near(quote), "minimum", near(minimum))
for bob in (2, 40):
    got = alice_after(bob * UNIT)
    print("bob", bob, "alice would get", near(got), "goes through" if got >= minimum else "reverts")
assert alice_after(2 * UNIT) >= minimum > alice_after(40 * UNIT)
assert alice_after(2 * UNIT) < quote
