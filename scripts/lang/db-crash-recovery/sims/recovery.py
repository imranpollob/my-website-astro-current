"""Crash at random points: replay must bring back every commit that was acknowledged, and only
what reached the log. Then: how much replay and page writing a checkpoint interval costs."""
import random

from _store import Store, random_transfer, replayed_from_start

ACCOUNTS = 200
TRIALS = 10_000


def one_trial(rng, interval):
    s = Store(ACCOUNTS)
    acked, history = 0, []
    for i in range(1, rng.randint(1, 60) + 1):
        random_transfer(rng, s)
        history.append(s.tail[-1])
        s.flush()                                   # strict: flush, then answer
        acked = s.lsn
        if rng.random() < 0.3 and s.dirty():        # pages reach the disk at any time
            s.write_page(rng.choice(s.dirty()))
        if i % interval == 0:
            if rng.random() < 0.1:                  # the power fails during a checkpoint
                s.checkpoint(stop_after=rng.randint(0, 3))
                break
            s.checkpoint()
    if rng.random() < 0.3:                          # one more record that never reached the disk
        random_transfer(rng, s)
    if rng.random() < 0.3:                          # the power fails again during recovery
        s.recover(stop_after=rng.randint(0, 5))
    replayed = s.recover()
    assert s.lsn == acked, "an acknowledged commit is missing"
    assert s.state() == replayed_from_start(ACCOUNTS, history[:acked])
    assert replayed <= interval, (replayed, interval)
    once = s.state()
    s.recover()
    assert s.state() == once, "recovering twice changed the result"
    assert sum(once.values()) == 100 * ACCOUNTS, "a transfer was half applied"


rng = random.Random(7)
for t in range(TRIALS):
    one_trial(rng, (5, 10, 20)[t % 3])
print(f"crashes {TRIALS}: every acknowledged transfer recovered, none half applied")

print("interval: page writes by checkpoints, average replay, longest replay, over 10000 commits")
rows = []
for interval in (10, 100, 1000):
    rng = random.Random(7)
    s = Store(1000)
    replay, since = [], 0
    for i in range(1, 10_001):
        random_transfer(rng, s)
        s.flush()
        since += 1
        replay.append(since)                        # records a crash right now would replay
        if i % interval == 0:
            s.checkpoint()
            since = 0
    avg = sum(replay) / len(replay)
    rows.append((s.page_writes, avg, max(replay)))
    print(f"every {interval}: {s.page_writes} {avg:.0f} {max(replay)}")
assert rows[0][0] > rows[1][0] > rows[2][0], "checkpointing more often writes more pages"
assert rows[0][1] < rows[1][1] < rows[2][1], "and replays less"
assert [r[2] for r in rows] == [10, 100, 1000]
assert rows[0][0] > 15 * rows[2][0], "a hundred times rarer: over fifteen times fewer page writes"
assert rows[2][1] > 50 * rows[0][1], "and far longer replay"
