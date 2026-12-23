"""Alice's four coins, Mallory's fresh address, the pooled wallet, dust and the gate."""
from fractions import Fraction as F

from _trace import AMOUNT_LIMIT, DEEP, SHARE_LIMIT, Book, decide, walk_back

HACK, FRESH = "hack", "fresh"


def story():
    b = Book(listed={HACK})
    b.fund(HACK, 10)
    b.fund("Carol", 3)
    b.pay("Carol", "Bob", 3)
    b.pay(HACK, FRESH, 10)
    b.pay(FRESH, "Alice", 1)  # Alice sells Mallory a bike
    b.pay("Bob", "Alice", 3)
    return b


b = story()
# first design: look the sender up, exact match only
first = lambda sender: "block" if sender in b.listed else "allow"
assert first(HACK) == "block" and first(FRESH) == "allow"
print("first design: listed", first(HACK), "fresh", first(FRESH))
# follow the money
assert b.nearest(FRESH) == 1 and b.share(FRESH) == 1
assert b.nearest("Alice") == 2 and b.share("Alice") == F(1, 4) and b.bal["Alice"] == 4
assert b.share("Alice", 1) == 0
print(f"alice coins {b.bal['Alice']} tainted {b.tainted('Alice')} share {int(b.share('Alice') * 100)} hops {b.nearest('Alice')}")
paid = {a: int(v) for a, to, v in b.log if to == "Alice"}
assert paid == {FRESH: 1, "Bob": 3}
print(f"alice paid fresh {paid[FRESH]} bob {paid['Bob']}")
assert b.share(HACK) == 1 and b.share(FRESH) == 1
print(f"shares hack {int(b.share(HACK) * 100)} fresh {int(b.share(FRESH) * 100)} fresh hops {b.nearest(FRESH)}")
# the walk back gives the same answer as the score carried forward
for who in ["Alice", "Bob", "Carol", FRESH]:
    for hops in range(1, 6):
        assert walk_back(b, who, len(b.log), hops, []) == b.share(who, hops), (who, hops)
assert decide(b, "Alice", 4) == "review" and decide(b, FRESH, 9) == "review"
assert decide(b, HACK, 0) == "block" and decide(b, "Bob", 1, to=HACK) == "block"
assert decide(story(), "Carol", 0) == "allow"
print("gate: alice", decide(b, "Alice", 4), "listed destination", decide(b, "Bob", 1, to=HACK))
assert SHARE_LIMIT == F(1, 10) and AMOUNT_LIMIT == 5
print(f"limits share {int(SHARE_LIMIT * 100)} amount {int(AMOUNT_LIMIT)}")

# share and amount: one percent of a huge deposit is still a lot
w = Book(listed={HACK})
w.fund(HACK, 100)
w.fund("whale", 9900)
w.pay(HACK, "mid", 100)
w.pay("mid", "whale", 100)
assert w.share("whale") == F(1, 100) and w.tainted("whale") == 100
assert w.share("whale") < F(1, 10) and decide(w, "whale", 10000) == "review"
print(f"whale deposit {w.bal['whale']} share {int(w.share('whale') * 100)} tainted {w.tainted('whale')}")

# a pooled service wallet: one tainted coin goes in, twenty customers withdraw
for stop in (False, True):
    p = Book(listed={HACK}, services={"pool"} if stop else set())
    p.fund(HACK, 1)
    p.fund("pool", 999)
    p.pay(HACK, "thief", 1)
    p.pay("thief", "pool", 1)
    users = [f"user{i}" for i in range(20)]
    for u in users:
        p.pay("pool", u, 1)
    flagged = sum(p.share(u) > 0 for u in users)
    assert flagged == (0 if stop else 20)
    print(f"pool stop={stop} customers tainted {flagged} of {len(users)}")

# dust: Mallory sends a speck to Carol, who holds fifty coins
SPECK = F(1, 1000)
d = story()
d.fund("Carol", 50)
d.pay(FRESH, "Carol", SPECK)
poison = d.bal["Carol"] if d.tainted("Carol") > 0 else 0
assert d.bal["Carol"] == 50 + SPECK and d.tainted("Carol") == SPECK
assert d.share("Carol") < F(1, 10000) and decide(d, "Carol", 50) == "allow"
assert poison == 50 + SPECK
print("dust share below percent 0.01")
print(f"dust speck {float(SPECK)} poison flags {float(poison):.0f} haircut flags {float(d.tainted('Carol'))}")

# a launderer who mixes and splits can slip under the share and amount limits
m = Book(listed={HACK})
m.fund(HACK, 4)
m.fund("mule", 96)
m.pay(HACK, "mule", 4)
assert m.share("mule") == F(4, 100) and decide(m, "mule", 100) == "allow"
print(f"mixed and split: share {int(m.share('mule') * 100)} tainted {m.tainted('mule')} {decide(m, 'mule', 100)}")
