"""A thousand takeovers with a freeze at a random point. Toy model, made up timings.

S1 wants to add 1 to a balance, S2 wants to add 3. S1 takes the lease, reads, computes and writes. A freeze
(or a slow network) can strike before the read, after the read, between S1's own lease check and its write,
or while the write is in flight. S2 asks for the lease until it gets it, then reads and writes.
A write that was reported as done but is missing from the final balance is a lost update.
"""
import random

from _toy import LEASE, LockService, Storage

START, ADD_S1, ADD_S2 = 5, 1, 3
POINTS = ("before read", "after read", "after check", "in flight", "none")


def trial(rng, guard, check):
    point = rng.choice(POINTS)
    freeze = rng.randint(1, 3 * LEASE) if point != "none" else 0
    s2_wants = rng.randint(1, LEASE)
    s2_gap = rng.randint(1, 4)  # S2's own time between its read and its write
    lock, box = LockService(), Storage(START, guard)
    done = []

    # S1's timeline: (time, step)
    t, steps = 0, []
    for name, before in (("read", "before read"), ("check", "after read"), ("send", "after check"), ("land", "in flight")):
        t += 1 + (freeze if point == before else 0)
        steps.append((t, name))
    token1 = lock.acquire("S1", 0)
    s1 = {"read": None, "stopped": False}
    events = [(when, 0, name) for when, name in steps]

    # S2 gets the lease as soon as it is free: when S1 releases it, or when it expires
    release_at = steps[-1][0]
    start2 = max(s2_wants, min(release_at + 0.5, LEASE))
    events += [(start2, 1, "read2"), (start2 + s2_gap, 1, "write2")]

    s2 = {}
    for now, _, name in sorted(events):
        if name == "read":
            s1["read"] = box.read(token1)
        elif name == "check" and check and now >= LEASE:
            s1["stopped"] = True  # S1 sees its lease is over and gives up
        elif name == "land":
            if not s1["stopped"] and box.write(token1, s1["read"] + ADD_S1):
                done.append(ADD_S1)
            lock.release("S1")
        elif name == "read2":
            s2["token"] = lock.acquire("S2", now)
            assert s2["token"] is not None and s2["token"] > token1
            s2["read"] = box.read(s2["token"])
        elif name == "write2":
            if box.write(s2["token"], s2["read"] + ADD_S2):
                done.append(ADD_S2)
    if guard:
        assert box.accepted == sorted(box.accepted)  # storage never goes back to an older token
    return box.balance != START + sum(done), freeze


def run(guard, check, n=1000, seed=7):
    rng = random.Random(seed)
    results = [trial(rng, guard, check) for _ in range(n)]
    assert not any(lost for lost, freeze in results if freeze == 0)  # no freeze, no trouble
    return sum(lost for lost, _ in results)


NONE = run(None, False)
CHECK = run(None, True)
WRITES = run("writes", False)
ALL = run("all", False)
assert 0 < CHECK < NONE and WRITES > 0 and ALL == 0
print(f"lost updates per 1000: lease only {NONE}")
print(f"lost updates per 1000: check the lease before writing {CHECK}")
print(f"lost updates per 1000: fence on writes only {WRITES}")
print(f"lost updates per 1000: fence on reads and writes {ALL}")
