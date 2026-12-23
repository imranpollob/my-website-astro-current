"""Shared toy model for the bc-pbs sims and figures. All amounts are invented examples, in whole ether."""
from fractions import Fraction

from Crypto.Hash import keccak

# ---------- a swap pool that keeps ether * coins fixed (as in the Solidity front-running short) ----------
POOL_ETHER, POOL_COINS = 120, 120
ALICE_IN, MALLORY_IN = 60, 60


def swap(pool_in, pool_out, amount_in):
    """Return (new pool_in, new pool_out, amount out). Exact, no fee."""
    new_in = pool_in + amount_in
    new_out = Fraction(pool_in * pool_out, new_in)
    return new_in, new_out, pool_out - new_out


def run_order(order):
    """Run the three transactions in the given order. Returns (Mallory's ether profit, Alice's coins)."""
    ether, coins = Fraction(POOL_ETHER), Fraction(POOL_COINS)
    held = alice = spent = got = Fraction(0)
    for tx in order:
        if tx == "alice_buy":
            ether, coins, alice = swap(ether, coins, ALICE_IN)
        elif tx == "mallory_buy":
            ether, coins, held = swap(ether, coins, MALLORY_IN)
            spent = Fraction(MALLORY_IN)
        elif tx == "mallory_sell":
            coins, ether, got = swap(coins, ether, held)
            held = Fraction(0)
    return got - spent, alice


ARRIVAL = ["alice_buy", "mallory_buy", "mallory_sell"]
SANDWICH = ["mallory_buy", "alice_buy", "mallory_sell"]

# ---------- a sealed-bid round for one slot ----------
LOCAL_VALUE = 3                                   # what V2 earns by building the block itself
BUILDERS = {"B1": (10, 8), "B2": (9, 7), "B3": (12, 9)}   # name: (block value, bid to the proposer)


def auction():
    winner = max(sorted(BUILDERS), key=lambda b: BUILDERS[b][1])
    value, bid = BUILDERS[winner]
    return winner, value, bid


# ---------- the header commits to the body (toy: real headers use SSZ roots, not this) ----------
BODY = ["tx one", "tx two", "tx three"]


def keccak256(data):
    return keccak.new(digest_bits=256, data=data).hexdigest()


def commitment(body):
    return keccak256("|".join(body).encode())


def short(h):
    return "0x" + h[:4] + "…" + h[-4:]
