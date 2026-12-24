"""Distributed key generation on the TOY curve: three servers, any two can act."""
from _toy import *

lines, public, pieces, shares, key = keygen()
x = sum(a for a, _ in lines.values()) % N          # computed here only, to check the claims
assert key == mul(x) and key is not None
for j in SERVERS:
    for i in SERVERS:
        assert piece_ok(pieces[i, j], j, public[i])                 # every honest piece passes
        assert not piece_ok((pieces[i, j] + 1) % N, j, public[i])   # every altered piece fails
for pair in ((1, 2), (1, 3), (2, 3)):
    assert combine({i: shares[i] for i in pair}) == x               # any two shares carry the key
assert x not in shares.values()                                     # no share is the key itself
for j in SERVERS:                                                   # one share fits every possible key
    assert len({combine({j: shares[j], (j % 3) + 1: other}) for other in range(N)}) == N
for i in SERVERS:
    print(f"S{i}: secret {lines[i][0]}, public part {public[i][0]}, sends " +
          ", ".join(f"S{j}:{pieces[i, j]}" for j in SERVERS))
print("shares", {f"S{j}": shares[j] for j in SERVERS})
print("public key", key)
print("whole key (never computed by any server)", x)
