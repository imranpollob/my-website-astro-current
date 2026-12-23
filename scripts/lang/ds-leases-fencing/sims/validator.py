"""A thousand frozen validators with a backup that takes over. Toy model, made up freeze lengths.

Machine one is about to vote in epoch f when it freezes for d epochs (d from 0 to 5), or for good (1 in 4).
The backup, holding the same key, takes over because the vote did not show up. A quick backup signs epoch f at
once. A careful one first listens for LISTEN epochs and stays off if it hears machine one. A machine that
wakes finishes its old vote and carries on. Two machines see the chain differently, so their votes differ.
"""
import random

from _toy import LISTEN, Signer

HORIZON = 12


def trial(rng, records, listen):
    dead = rng.random() < 0.25
    d = None if dead else rng.randint(0, 5)
    one = Signer()
    backup = one if records == "shared" else Signer()
    wait = LISTEN if listen else 0
    heard = listen and d is not None and d <= LISTEN
    start = None if heard else (wait + 1 if listen else 0)  # epochs after f
    signed = {}  # epoch -> set of votes that got signed

    def cast(signer, epoch, vote):
        if records == "none" or signer.sign(epoch, vote):
            signed.setdefault(epoch, set()).add(vote)

    for e in range(HORIZON):
        if start is not None and e >= start:
            cast(backup, e, f"new view {e}")
        if d is not None and e == d:  # wakes: finishes the old vote, then this epoch's
            cast(one, 0, "old view 0")
        if d is not None and e >= d and e > 0:
            cast(one, e, f"old view {e}")
    double = any(len(votes) > 1 for votes in signed.values())
    refused = one.refused + (0 if backup is one else backup.refused)
    return double, d, refused


def run(records, listen, n=1000, seed=7):
    rng = random.Random(seed)
    return [trial(rng, records, listen) for _ in range(n)]


none, own, shared, careful = run("none", False), run("own", False), run("shared", False), run("own", True)
woke = sum(d is not None for _, d, _ in own)
NONE = sum(x for x, _, _ in none)
OWN = sum(x for x, _, _ in own)
SHARED = sum(x for x, _, _ in shared)
CAREFUL = sum(x for x, _, _ in careful)
REFUSALS = sum(r > 0 for _, _, r in shared)
assert NONE == OWN == woke > 0  # a private record is no help across two machines
assert SHARED == 0 and REFUSALS == woke
assert all(not x for x, d, _ in careful if d is None or d <= LISTEN)
assert all(x for x, d, _ in careful if d is not None and d > LISTEN)  # slept through the listening
assert 0 < CAREFUL < OWN
print(f"per 1000 freezes: {woke} machines wake up again")
print(f"double signed with no record: {NONE}")
print(f"double signed with a record on each machine: {OWN}")
print(f"double signed with a record on each machine, backup listens {LISTEN} epochs first: {CAREFUL}")
print(f"double signed with one shared record: {SHARED}, takeovers where it refused: {REFUSALS}")
