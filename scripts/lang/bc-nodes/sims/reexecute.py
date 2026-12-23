from _node import BLOCK, START, check_block, forged, root, run_block

steps = run_block(START, BLOCK)
after = steps[-1]
for i, s in enumerate(steps):
    print("after", i, "payments:", " ".join(f"{n}={b}" for n, (b, _) in sorted(s.items())))
assert [steps[1][n][0] for n in ("Alice", "Bob")] == [5, 3]
assert [after[n][0] for n in ("Alice", "Bob", "Carol", "Mallory")] == [6, 3, 4, 1]

# the honest proposer claims the real root
honest = root(after)
assert check_block(START, BLOCK, honest) == (True, "ok")
print("honest block: claimed", honest[:8], "computed", honest[:8], "-> accept")

# Mallory: same payments, but the claimed root gives Mallory money from nowhere
claimed = root(forged(after))
ok, why = check_block(START, BLOCK, claimed)
assert (ok, why) == (False, "state root mismatch") and claimed[:8] != honest[:8]
print("Mallory block: claimed", claimed[:8], "computed", honest[:8], "->", why)

# other rule breaks are refused too
for bad in [("Mallory", "Mallory", "Bob", 1000, 0), ("Mallory", "Alice", "Mallory", 1, 0),
            ("Alice", "Alice", "Bob", 3, 1)]:
    ok, why = check_block(START, [bad], honest)
    assert not ok
    print("refused:", why)
assert START["Alice"] == (8, 0)   # a refused block never touches the node's state
