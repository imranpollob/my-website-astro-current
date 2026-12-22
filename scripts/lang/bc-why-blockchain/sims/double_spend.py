"""A toy ledger: Mallory owns one coin and pays both Bob and Carol with it.

figures.py imports this module, so every balance and node verdict on the cards comes from here.
"""
START = {"Mallory": 1, "Bob": 0, "Carol": 0}
TO_BOB = ("Mallory", "Bob", 1)
TO_CAROL = ("Mallory", "Carol", 1)

# A toy network: six nodes on a line from 0 to 100. Bob's payment enters at the left end and
# Carol's at the right end, at the same moment. A message needs one time step per unit of distance.
NODES = [(8, 0), (24, 1), (40, 0), (60, 1), (76, 0), (92, 1)]  # (distance from the left, row)
ENTRY = {TO_BOB: 0, TO_CAROL: 100}


def apply(payments, check=True):
    """Replay payments in order. Returns (balances, verdict for each payment)."""
    bal, verdicts = dict(START), []
    for who, to, amount in payments:
        ok = not check or bal[who] >= amount
        if ok:
            bal[who] -= amount
            bal[to] += amount
        verdicts.append(ok)
    return bal, verdicts


def arrival_order(x):
    """The two payments in the order a node at distance x hears them."""
    return sorted(ENTRY, key=lambda p: abs(x - ENTRY[p]))


BOB_FIRST = apply([TO_BOB, TO_CAROL])
CAROL_FIRST = apply([TO_CAROL, TO_BOB])
NO_CHECK = apply([TO_BOB, TO_CAROL], check=False)
COPIES = [apply(arrival_order(x))[0] for x, _ in NODES]
AGREED = [TO_BOB, TO_CAROL]  # the one order everybody replays
AFTER = [apply(AGREED)[0] for _ in NODES]
WINNER = [next(n for n in ("Bob", "Carol") if c[n] == 1) for c in COPIES]


def fmt(bal):
    return " ".join(f"{k}={bal[k]}" for k in ("Mallory", "Bob", "Carol"))


# Facts the cards state.
assert BOB_FIRST == ({"Mallory": 0, "Bob": 1, "Carol": 0}, [True, False])
assert CAROL_FIRST == ({"Mallory": 0, "Bob": 0, "Carol": 1}, [True, False])
assert BOB_FIRST[0] != CAROL_FIRST[0]
for bal in (START, BOB_FIRST[0], CAROL_FIRST[0]):
    assert sum(bal.values()) == 1  # one coin exists
assert NO_CHECK[0] == {"Mallory": -1, "Bob": 1, "Carol": 1}  # without a check, Bob and Carol both "have" it
assert WINNER == ["Bob", "Bob", "Bob", "Carol", "Carol", "Carol"]
assert len({fmt(c) for c in COPIES}) == 2  # the copies disagree
assert len({fmt(c) for c in AFTER}) == 1 and AFTER[0] == BOB_FIRST[0]  # one order, one result

if __name__ == "__main__":
    print("start      ", fmt(START))
    print("Bob first  ", fmt(BOB_FIRST[0]), "accepted", BOB_FIRST[1])
    print("Carol first", fmt(CAROL_FIRST[0]), "accepted", CAROL_FIRST[1])
    print("no check   ", fmt(NO_CHECK[0]))
    for (x, _), c, w in zip(NODES, COPIES, WINNER):
        print(f"node at {x:2d}: {fmt(c)} ({w} heard first)")
    print("one order  ", fmt(AFTER[0]), "on all", len(AFTER), "nodes")
