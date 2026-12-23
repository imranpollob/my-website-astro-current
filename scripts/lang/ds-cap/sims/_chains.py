"""Toy models of one network cut under three chain rules. Nobody lies: only the link is cut.

Side A holds 60 percent of the mining power or stake (N1, N2, N3), side B 40 percent (N4, N5).
"""
import random
from fractions import Fraction

SHARE_A, SHARE_B = 60, 40
ALT_A, ALT_B = 70, 30        # a second split, where one side still has a quorum
TWO_THIRDS = Fraction(2, 3)

# ---------- most-work (longest) chain ----------
BLOCK_MINUTES = 10          # toy: one block every ten minutes at full power, difficulty unchanged
CUT_MINUTES = 24 * 60


def mine(share, rng, minutes=CUT_MINUTES):
    """Blocks a side finds in the cut: exponential gaps at its share of the power."""
    t, n = 0.0, 0
    while True:
        t += rng.expovariate(share / 100 / BLOCK_MINUTES)
        if t > minutes:
            return n
        n += 1


def pow_cut(seed=7):
    rng = random.Random(seed)
    a, b = mine(SHARE_A, rng), mine(SHARE_B, rng)
    winner = "A" if a > b else "B"
    dropped = min(a, b)
    return {"A": a, "B": b, "winner": winner, "dropped": dropped}


# ---------- a BFT chain that needs more than two thirds ----------
def can_commit(share, total=100):
    return Fraction(share, total) > TWO_THIRDS


# ---------- Ethereum-like: blocks by slot, finality by two thirds ----------
SLOTS = 100
FINAL_BEFORE = 1000         # made-up block number of the last finalized block when the cut starts


def eth_cut(seed=7):
    """Each slot has one proposer, drawn by stake. A side only gets the blocks of its own proposers."""
    rng = random.Random(seed)
    slots = ["A" if rng.random() < SHARE_A / 100 else "B" for _ in range(SLOTS)]
    head = {s: FINAL_BEFORE + slots.count(s) for s in "AB"}
    final = {s: FINAL_BEFORE for s in "AB"}                   # neither side can reach two thirds
    for s, share in (("A", SHARE_A), ("B", SHARE_B)):
        if can_commit(share):
            final[s] = head[s]
    return {"slots": slots, "head": head, "final": final}


# ---------- the inactivity leak, as pure arithmetic ----------
def stake_left_needed(present):
    """The other side's stake must fall below this before `present` is two thirds of what is left."""
    return Fraction(present) / 2          # present / (present + other) >= 2/3  <=>  other <= present / 2
