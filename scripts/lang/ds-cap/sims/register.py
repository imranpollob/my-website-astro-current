"""Toy of the Gilbert and Lynch argument: two servers hold one value, the link between them is cut.

S1 takes the write. S2 gets a read that starts after the write finished. Nobody lies or crashes.
"""
OLD, SPEND = 10, 4
NEW = OLD - SPEND


def run(write_happens, mode, cut=True):
    """Return (S2's local state before it replies, its reply). mode: 'refuse' or 'answer'."""
    s1, s2 = OLD, OLD
    if write_happens:
        s1 -= SPEND                      # the write completes on S1
        if not cut:
            s2 = s1                      # the update crosses the link
    heard = s2
    if mode == "refuse" and cut:
        return heard, "error: try later"
    return heard, heard


def linearizable(reply):
    """A read that starts after the write finished must return the new value (an error returns no value)."""
    return reply == "error: try later" or reply == NEW


# S2 cannot tell whether the write happened: its state is the same either way.
assert run(True, "answer")[0] == run(False, "answer")[0] == OLD

_, stale = run(True, "answer")
assert stale == OLD and not linearizable(stale)           # available, but not linearizable
_, refused = run(True, "refuse")
assert refused == "error: try later" and linearizable(refused)   # linearizable, but not available
_, healthy = run(True, "refuse", cut=False)
assert healthy == NEW and linearizable(healthy)           # no cut: both at once

# Every reply S2 could give: any value it has seen, or no value. None is both a fresh answer and an answer.
options = [OLD, "error: try later"]
assert not any(r != "error: try later" and linearizable(r) for r in options)

print(f"balance {OLD}, spend {SPEND} on S1, S1 now {NEW}")
print(f"cut, S2 answers: {stale} (stale), linearizable: {linearizable(stale)}")
print(f"cut, S2 refuses: {refused}, linearizable: {linearizable(refused)}, available: False")
print(f"no cut: S2 answers {healthy}, linearizable and available")
