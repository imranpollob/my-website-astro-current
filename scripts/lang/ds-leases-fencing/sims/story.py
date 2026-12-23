"""The walks the cards draw, stepped through the toy models and asserted."""
from _toy import LEASE, LISTEN, LockService, Signer, Storage

START, ADD_S1, ADD_S2 = 5, 1, 3
EPOCH = 104


def balance_walk(guard):
    """S1 reads, freezes past its lease; S2 takes over and writes; then S1 wakes and writes."""
    lock, box = LockService(), Storage(START, guard)
    t1 = lock.acquire("S1", 0)
    seen1 = box.read(t1)
    assert lock.acquire("S2", LEASE - 1) is None  # still S1's
    t2 = lock.acquire("S2", LEASE + 2)            # S1 is frozen, its lease has run out
    seen2 = box.read(t2)
    ok2 = box.write(t2, seen2 + ADD_S2)
    ok1 = box.write(t1, seen1 + ADD_S1)
    return t1, t2, seen1, seen2, ok2, seen2 + ADD_S2, ok1, seen1 + ADD_S1, box.balance


def vote_walk(shared):
    """Machine one is about to vote when it freezes. The backup votes, then machine one finishes."""
    one = Signer()
    backup = one if shared else Signer()
    old_vote, new_vote = "block X", "block Y"  # machine one saw an older head
    ok_backup = backup.sign(EPOCH, new_vote)
    ok_one = one.sign(EPOCH, old_vote)
    return ok_backup, ok_one, new_vote, old_vote


def listen_walk(frozen_for=4):
    """A careful backup listens first, but machine one sleeps longer. Epochs are counted from the freeze."""
    one, backup = Signer(), Signer()
    listens = [e for e in range(1, LISTEN + 1) if e < frozen_for]
    assert len(listens) == LISTEN  # machine one stays silent all through the listening
    start, wake = LISTEN + 1, frozen_for
    assert start < wake and backup.sign(EPOCH + start, "backup view")
    assert backup.sign(EPOCH + wake, "backup view") and one.sign(EPOCH + wake, "old view")  # signed twice
    return listens, start, wake


t1, t2, s1, s2, ok2, v2, ok1, v1, end = balance_walk(None)
assert (t1, t2) == (33, 34) and s1 == s2 == START and ok1 and ok2 and (v2, v1, end) == (8, 6, 6)
print(f"lease {LEASE} s, tokens {t1} then {t2}")
print(f"no fence: S1 reads {s1}, S2 reads {s2} and writes {v2}, S1 wakes and writes {v1}: balance {end}, +{ADD_S2} lost")
for guard in ("writes", "all"):
    r = balance_walk(guard)
    assert r[4] is True and r[6] is False and r[8] == v2
    print(f"fence on {guard}: S1's write with token {t1} is refused: balance {r[8]}")
ok_b, ok_1, nv, ov = vote_walk(False)
assert ok_b and ok_1 and nv != ov
print(f"two records: epoch {EPOCH} signed twice ({nv} and {ov})")
ok_b, ok_1, nv, ov = vote_walk(True)
assert ok_b and not ok_1
print(f"one record: backup's {nv} signed, machine one's {ov} refused")
listens, start, wake = listen_walk()
print(f"listening: backup hears nothing in epochs {[EPOCH + e for e in listens]}, signs from {EPOCH + start}; "
      f"machine one wakes in {EPOCH + wake} and both sign it")
