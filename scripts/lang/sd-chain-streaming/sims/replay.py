"""A client reconnects with the last offset it handled. The log is a toy."""

FIRST, LAST_SAVED, HEAD = 4_809, 4_812, 4_816


class TooOld(Exception):
    pass


# offset -> account touched
LOG = {4_809: "alice", 4_810: "bob", 4_811: "alice", 4_812: "alice", 4_813: "alice",
       4_814: "bob", 4_815: "alice", 4_816: "alice"}
assert list(LOG) == list(range(FIRST, HEAD + 1))
WATCH = {"alice"}                                    # Alice's filter


def read_after(log, offset):
    """Every matching entry after offset, or an error if part of the gap is gone."""
    if offset + 1 < min(log):
        raise TooOld(f"oldest kept is {min(log)}")
    return [o for o in sorted(log) if o > offset and log[o] in WATCH]


handled = [o for o in sorted(LOG) if o <= LAST_SAVED and LOG[o] in WATCH]
assert handled[-1] == LAST_SAVED
replayed = read_after(LOG, LAST_SAVED)
want_all = [o for o in sorted(LOG) if LOG[o] in WATCH]
assert handled + replayed == want_all                # no gaps, no duplicates
assert 4_814 not in replayed                         # the filter is applied on replay too

# Reconnecting without an offset: only what comes after it connects.
naive = handled + [o for o in want_all if o > HEAD]
lost = [o for o in want_all if o not in naive]
assert lost == [4_813, 4_815, 4_816]

# A crash after handling 4813 but before saving the number: it arrives twice and is skipped.
seen, saved, again = [4_813], LAST_SAVED, read_after(LOG, LAST_SAVED)
highest = 4_813                                      # recorded with the work itself
applied = seen + [o for o in again if o > highest]
assert applied == replayed

# Retention: the log no longer holds everything after offset 4807.
try:
    read_after(LOG, 4_807)
    raise AssertionError("must refuse")
except TooOld as e:
    refused = str(e)

print(f"first kept {FIRST}")
print(f"last saved {LAST_SAVED}")
print(f"head {HEAD}")
print("matching " + " ".join(f"{o}" for o in want_all))
print("replayed " + " ".join(f"{o}" for o in replayed))
print("lost without offset " + " ".join(f"{o}" for o in lost))
print(f"offset 4807 refused: {refused}")
