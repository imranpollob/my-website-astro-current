"""Ask a second node by hash after a broadcast times out. Toy chain with made-up times in seconds.

Alice sends to N1. N1 may never get it, may be slow, or may get it and pass it on (with only the
reply lost, or with the reply lost after it is already in a block). N2 hears by gossip. A block is
made every 12 seconds and takes any transaction that reached the network at least 1 second before.
No reorgs.
"""
import math
import random

rng = random.Random(7)
RUNS, TIMEOUT, SLOT, SETTLED = 10_000, 5.0, 12.0, 120.0


def one_run():
    story = rng.choice(["never got it", "slow", "passing it on", "already in a block"])
    offset = rng.uniform(0, SLOT)                            # time of the first block
    if story == "never got it":
        return story, None, None, offset
    arrive = 0.1
    if story == "slow":
        arrive += rng.uniform(TIMEOUT, 30.0)                 # N1 holds it long past the timeout
    if story == "already in a block":
        offset = rng.uniform(arrive + 1.0, TIMEOUT - 0.1)    # a block comes before the timeout
    at_n2 = arrive + rng.uniform(0.2, 2.0)                   # gossip delay to N2
    first = offset
    while first < at_n2 + 1.0:
        first += SLOT
    return story, at_n2, first, offset


def ask(now, at_n2, block_at):
    """What N2 answers about the hash: null, pending or block."""
    if block_at is not None and now >= block_at:
        return "block"
    if at_n2 is not None and now >= at_n2:
        return "pending"
    return "null"


def nonce(now, block_at, mine=7):
    """Alice's account nonce in N2's latest block."""
    return mine + 1 if block_at is not None and now >= block_at else mine


early_null = early_null_landed = 0
for _ in range(RUNS):
    story, at_n2, block_at, _ = one_run()
    lands = block_at is not None
    early = ask(TIMEOUT, at_n2, block_at)
    if early == "null":
        early_null += 1
        early_null_landed += lands
    else:
        assert lands                                          # pending or block: it reached the network
    late = ask(SETTLED, at_n2, block_at)
    assert late == ("block" if lands else "null")             # once settled, the lookup matches the truth
    assert nonce(SETTLED, block_at) == (8 if lands else 7)    # and so does the nonce
print(f"runs {RUNS}")
print(f"early lookups that found nothing: {early_null}")
print(f"of those, landed anyway: {early_null_landed}")
print("after settling, lookup matched the truth in every run")
assert 0 < early_null_landed < early_null

# The walk on the card: one slow-N1 run, asked three times.
ARRIVE, AT_N2, BLOCK_AT, FIRST_BLOCK = 7.0, 8.0, 12.0, 101
for now in (5.0, 9.0, 13.0):
    a = ask(now, AT_N2, BLOCK_AT)
    print(f"walk at {now:.0f} s: N2 says {a}" + (f" {FIRST_BLOCK}" if a == "block" else "") + f", nonce {nonce(now, BLOCK_AT)}")
assert [ask(t, AT_N2, BLOCK_AT) for t in (5.0, 9.0, 13.0)] == ["null", "pending", "block"]
assert [nonce(t, BLOCK_AT) for t in (5.0, 9.0, 13.0)] == [7, 7, 8]
