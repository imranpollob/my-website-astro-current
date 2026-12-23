"""Files checked per read as files pile up, and a check of every read against a plain dict."""
import random

from _lsm import LSM

KEYS, CAP, READS = 10_000, 1_000, 20_000


def build(n, rng):
    db = LSM(CAP)
    written = set()
    while len(db.files) < n:
        k = rng.randrange(KEYS)
        db.put(k, rng.randrange(1000))
        written.add(k)
    assert not db.mem
    return db, sorted(written)


rng = random.Random(7)
averages = []
for n in (1, 2, 4, 8):
    db, written = build(n, rng)
    total = 0
    for _ in range(READS):
        value, checked, _where = db.get(rng.choice(written))
        assert value is not None and 1 <= checked <= n
        total += checked
    missing = db.get(KEYS + 1)
    assert missing[0] is None and missing[1] == n
    averages.append(total / READS)
    print(f"files {n} average checked {total / READS:.1f} missing key checks {missing[1]}")
assert averages == sorted(averages) and averages[0] == 1

# Every read must match a plain dict: puts, deletes, flushes and power cuts at random.
rng = random.Random(11)
db, truth, reads, cuts = LSM(50), {}, 0, 0
for step in range(60_000):
    k = rng.randrange(600)
    roll = rng.random()
    if roll < 0.45:
        v = rng.randrange(1000)
        db.put(k, v)
        truth[k] = v
    elif roll < 0.55:
        db.delete(k)
        truth.pop(k, None)
    elif roll < 0.551:
        db.power_cut()
        cuts += 1
    else:
        assert db.get(k)[0] == truth.get(k), (step, k)
        reads += 1
assert len(db.files) > 20 and cuts > 20
print("reads checked against a plain dict", reads, "wrong 0")
