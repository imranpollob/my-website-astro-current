"""Strict commit: flush the log, then answer. Relaxed: answer, flush a moment later. Crash both at
random times. Strict loses nothing that was answered. Relaxed loses the latest few, never one in
the middle. A drive that lies about the flush breaks strict too."""
import random

from _store import Store, random_transfer, replayed_from_start

ACCOUNTS = 100


def run(rng, strict, commits, every, lying=False):
    """every: the relaxed background flush runs after this many commits."""
    s = Store(ACCOUNTS)
    history, drive_cache = [], []
    for i in range(1, commits + 1):
        random_transfer(rng, s)
        history.append(s.tail[-1])
        if strict or i % every == 0:
            if lying:
                drive_cache += s.tail          # "done", but only as far as the drive's cache
                s.tail = []
                if i % every == 0:
                    s.log += drive_cache       # the drive gets round to it later
                    drive_cache = []
            else:
                s.flush()
    s.recover()
    kept = s.log[-1][0] if s.log else 0
    assert s.state() == replayed_from_start(ACCOUNTS, history[:kept]), "not a clean prefix"
    return commits, kept


rng = random.Random(7)
lost = {"strict": 0, "relaxed": 0, "lying": 0}
for _ in range(10_000):
    commits, every = rng.randint(1, 40), rng.randint(2, 6)
    for name, strict, lying in (("strict", True, False), ("relaxed", False, False), ("lying", True, True)):
        acked, kept = run(random.Random(rng.random()), strict, commits, every, lying)
        lost[name] += acked - kept
assert lost["strict"] == 0 and lost["relaxed"] > 0 and lost["lying"] > 0
print("10000 crashes, answered commits lost: strict 0, relaxed more than 0, lying drive more than 0")

# the case the card draws: eight commits, the relaxed flush every three
print("relaxed flushes after commits: " + " ".join(str(i) for i in range(1, 9) if i % 3 == 0))
for name, strict in (("strict", True), ("relaxed", False)):
    acked, kept = run(random.Random(7), strict, 8, 3)
    print(f"{name}: answered {acked}, kept {kept}, lost {acked - kept}")
