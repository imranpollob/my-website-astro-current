"""A toy month with 20 machines of 500 validators. Twelve times a machine goes quiet: four had died,
four were only cut off from the monitor and kept signing, four froze and woke up later.

fast: a spare holding its own copy of the keys and an empty record starts after one quiet epoch.
slow: after the quiet epoch the standby listens for three more, starts only if it never saw the keys
      vote, and asks the one shared signer, whose record refuses a second different vote."""
import random

from _record import Record, Vote, slashable
from _spec import STAKE, behind_per_epoch, eth, slashed_behind

MACHINES, PER_MACHINE = 20, 500
NOTICE, LISTEN = 1, 3                  # epochs
HUMAN = 10                             # epochs both copies run before someone notices (made up)
DIFFER = 0.02                          # chance per validator and epoch that the two views differ (made up)


def trace(rng):
    events = []
    for kind in ["dead"] * 4 + ["cut off"] * 4 + ["froze"] * 4:
        events.append((kind, rng.randint(5, 30)))       # epochs cut off or frozen
    rng.shuffle(events)
    return events


def clashing(rng, epochs):
    """How many of one machine's validators are asked for two different votes while both copies run."""
    return sum(1 for _ in range(PER_MACHINE) if any(rng.random() < DIFFER for _ in range(epochs)))


def ask_twice(validators, shared):
    """Each of these validators' two copies asks to sign its own vote for one epoch, behind one shared
    record or behind one record each. Returns (slashed: both got signed, refused)."""
    slashed = refused = 0
    for _ in range(validators):
        standby = Record()
        old = standby if shared else Record()
        new_view, old_view = Vote(9, 10, "Y"), Vote(9, 10, "X")
        a, b = standby.sign_vote(new_view), old.sign_vote(old_view)
        if a is True and b is True and slashable(new_view, old_view):
            slashed += 1
        elif b is not True:
            refused += 1
    return slashed, refused


def fast(rng, events):
    missed = slashed = 0
    for kind, length in events:
        missed += 0 if kind == "cut off" else NOTICE * PER_MACHINE
        if kind == "cut off":
            slashed += ask_twice(clashing(rng, max(0, length - NOTICE)), shared=False)[0]
        elif kind == "froze" and length > NOTICE:
            slashed += ask_twice(clashing(rng, HUMAN), shared=False)[0]     # the old machine wakes and signs
    return missed, slashed


def slow(rng, events):
    missed = slashed = refused = 0
    for kind, length in events:
        if kind == "cut off":
            continue                                     # the standby hears the keys and stays off
        missed += min(length if kind == "froze" else 10**9, NOTICE + LISTEN) * PER_MACHINE
        if kind == "froze" and length > NOTICE + LISTEN:
            s, r = ask_twice(clashing(rng, HUMAN), shared=True)
            slashed, refused = slashed + s, refused + r
    return missed, slashed, refused


def cost(missed, slashed):
    return missed * behind_per_epoch() + (slashed * slashed_behind(slashed * STAKE) if slashed else 0)


for seed in range(200):
    ev = trace(random.Random(seed))
    fm, fs = fast(random.Random(seed + 1), ev)
    sm, ss, _ = slow(random.Random(seed + 1), ev)
    assert ss == 0 and fs > 0 and fm < sm

events = trace(random.Random(7))
fm, fs = fast(random.Random(8), events)
sm, ss, refused = slow(random.Random(8), events)
fc, sc = cost(fm, fs), cost(sm, ss)
assert len(events) == 12 and sum(k == "dead" for k, _ in events) == 4 and ss == 0 and refused > 0
assert fs > 500 and fc > 100 * sc and sm == 4 * fm        # "four times as many votes"
print(f"machines {MACHINES} with {PER_MACHINE} validators each; quiet 12 times, 4 really dead")
print(f"fast: missed {fm} validator epochs, slashed {fs}, behind {eth(fc):.1f} eth")
print(f"slow: missed {sm} validator epochs, slashed {ss}, refused requests {refused}, behind {eth(sc):.3f} eth")
