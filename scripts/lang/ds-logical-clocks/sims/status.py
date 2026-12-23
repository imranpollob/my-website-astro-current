"""Two servers edit one withdrawal record. Vector clocks as Dynamo uses them: one (server, counter)
list per version, raised by the server that handles the write. A toy."""


def bump(clock, server):
    c = dict(clock)
    c[server] = c.get(server, 0) + 1
    return c


def ancestor(a, b):
    """a is an ancestor of b: every counter in a is less than or equal to b's."""
    return all(n <= b.get(s, 0) for s, n in a.items())


def store(versions, value, clock):
    """Keep every version that the others do not descend from."""
    kept = [(v, c) for v, c in versions if not ancestor(c, clock)]
    return kept + [(value, clock)]


START = ("pending", bump({}, "S1"))                        # S1 writes the record
CANCEL = ("cancelled", bump(START[1], "S1"))               # Alice cancels, handled by S1
APPROVE = ("approved", bump(START[1], "S2"))               # the risk check on S2 read the same version
assert START[1] == {"S1": 1} and CANCEL[1] == {"S1": 2} and APPROVE[1] == {"S1": 1, "S2": 1}
assert ancestor(START[1], CANCEL[1]) and ancestor(START[1], APPROVE[1])
assert not ancestor(CANCEL[1], APPROVE[1]) and not ancestor(APPROVE[1], CANCEL[1])     # a conflict

versions = store([START], *CANCEL)
assert [v for v, _ in versions] == ["cancelled"]           # a descendant replaces its ancestor
versions = store(versions, *APPROVE)
CONFLICT = [v for v, _ in versions]
assert CONFLICT == ["cancelled", "approved"]               # both kept

# One number instead: each edit gets 2, and a tie break by server name keeps S2's silently.
ONE = 1                                                     # the record's single number
TWO = ONE + 1                                               # both edits read it and add one
single = max([(TWO, "S1", "cancelled"), (TWO, "S2", "approved")])
SINGLE_KEEPS = single[2]
assert SINGLE_KEEPS == "approved"

# The application resolves it with its own rule (a choice, not something the clock gives):
merged_clock = {"S1": 2, "S2": 1}
MERGED = ("cancelled", bump(merged_clock, "S1"))
assert MERGED[1] == {"S1": 3, "S2": 1}
assert ancestor(CANCEL[1], MERGED[1]) and ancestor(APPROVE[1], MERGED[1])
assert [v for v, _ in store(versions, *MERGED)] == ["cancelled"]

if __name__ == "__main__":
    for v, c in (START, CANCEL, APPROVE, MERGED):
        print(v, sorted(c.items()))
    print("vector clocks keep:", " and ".join(CONFLICT))
    print("one number keeps only:", SINGLE_KEEPS)
