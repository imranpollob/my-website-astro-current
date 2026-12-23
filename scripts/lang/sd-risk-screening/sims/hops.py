"""More hops: more laundering caught, and more honest customers flagged. A toy economy with
known owners, so a false alarm has a meaning. The limits at the gate are those in _trace.py."""
import random
from fractions import Fraction as F

from _trace import Book, decide

rng = random.Random(7)
b = Book(listed={"hack"})
b.fund("hack", 1000)

# Mallory hides twenty deposits behind chains of one to five hops.
thieves = []
for length in range(1, 6):
    for n in range(4):
        prev = "hack"
        for step in range(length):
            here = f"m{length}-{n}-{step}"
            b.pay(prev, here, 20)
            prev = here
        thieves.append(prev)

# Honest people pay each other. Mallory also shops with stolen coins now and then.
honest = [f"h{i}" for i in range(200)]
for h in honest:
    b.fund(h, rng.randint(5, 40))
b.pay("hack", "spender", 200)
for t in range(600):
    if t % 40 == 0:
        b.pay("spender", rng.choice(honest), rng.randint(5, 15))
    a, c = rng.sample(honest, 2)
    if b.bal[a] >= 1:
        b.pay(a, c, max(1, int(b.bal[a] * F(rng.randint(10, 60), 100))))
depositors = sorted(rng.sample([h for h in honest if b.bal[h] >= 1], 100))

rows = []
for limit in range(1, 6):
    caught = sum(decide(b, w, b.bal[w], hops=limit) != "allow" for w in thieves)
    false = sum(decide(b, w, b.bal[w], hops=limit) != "allow" for w in depositors)
    touch = sum(b.tainted(w, limit) > 0 for w in depositors)  # poison: any trace at all
    rows.append((limit, caught, false, touch))
    print(f"limit {limit} caught {caught} of {len(thieves)} honest flagged share rule {false} any trace {touch} of {len(depositors)}")
assert [r[1] for r in rows] == [4, 8, 12, 16, 20]
falses, touched = [r[2] for r in rows], [r[3] for r in rows]
assert falses == sorted(falses) and touched == sorted(touched)
assert touched == [0, 11, 20, 29, 34]  # the numbers the card speaks
assert falses == [0, 11, 11, 11, 11]
