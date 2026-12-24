"""Toy curve: nonces that never repeat but always come out small still give the key away.

In this toy every nonce is below 8, and the attacker knows that. Each signature then leaves only the keys
whose nonce would be small. Real attacks use lattice math; here all 30 keys are simply crossed out.
"""
import _toy as T

LIMIT = 8
USED = [("pay Bob 5", 3), ("pay Gus 9", 5), ("pay Hal 6", 7)]
pub = T.mul(T.KEY)
assert len({k for _, k in USED}) == len(USED) and all(0 < k < LIMIT for _, k in USED)

left = set(range(1, T.N))
steps = []
for msg, nonce in USED:
    r, s = T.sign(T.KEY, nonce, msg)
    assert T.verify(pub, msg, (r, s))
    ok = {d for d in range(1, T.N) if 0 < (T.h(msg) + r * d) * pow(s, -1, T.N) % T.N < LIMIT}
    assert T.KEY in ok
    left &= ok
    steps.append(sorted(left))

assert [len(x) for x in steps][-1] == 1 and steps[-1] == [T.KEY]
assert len(steps[0]) > len(steps[1]) > len(steps[2])
for i, x in enumerate(steps, 1):
    print("after signature", i, "keys left", len(x), x)
