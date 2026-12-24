"""Proactive refresh on the TOY curve: every share changes, the public key does not."""
from _toy import *

lines, public, _, old, key = keygen()
x = sum(a for a, _ in lines.values()) % N
pieces, new = refresh(old)
assert all(new[j] != old[j] for j in SERVERS)                      # every share changed
assert mul(combine({1: new[1], 3: new[3]})) == key                  # same public key
for pair in ((1, 2), (1, 3), (2, 3)):
    two = {i: new[i] for i in pair}
    assert combine(two) == x and verify(sign(new, key, pair), key)
mixed = {1: old[1], 3: new[3]}                                      # a share stolen before the refresh
assert combine(mixed) != x
assert not verify(sign(mixed, key, (1, 3)), key)
assert combine({1: old[1], 3: old[3]}) == x                         # two old shares kept: still the key
assert combine({1: new[1], 3: new[3]}) == x
print("old shares", old)
print("zero-line pieces for S1..S3", {f"S{i}": [pieces[i, j] for j in SERVERS] for i in SERVERS})
print("new shares", new)
print("public key still", key)
print("old S1 with new S3 gives", combine(mixed), "not the key", x)
print("old S1 with old S3 still gives", combine({1: old[1], 3: old[3]}))
# the values the cards show
assert new == {1: 14, 2: 2, 3: 21} and old == {1: 24, 2: 22, 3: 20}
assert [sum(pieces[i, j] for i in SERVERS) % N for j in SERVERS] == [21, 11, 1]
