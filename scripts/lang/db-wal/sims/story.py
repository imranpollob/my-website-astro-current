"""The two small stories on the cards, checked at every step the power can fail."""

# General idea: Alice pays Bob 3, and each balance is on its own page.
A0, B0, PAY = 10, 5, 3
A1, B1 = A0 - PAY, B0 + PAY

pages = [("alice", A1), ("bob", B1)]
for cut in range(len(pages) + 1):
    disk = {"alice": A0, "bob": B0}
    disk.update(pages[:cut])
    if cut == 1:
        assert disk == {"alice": A1, "bob": B0} and sum(disk.values()) == A0 + B0 - PAY
print("no log, cut between the two page writes", A1, B0, "total", A1 + B0, "was", A0 + B0)

log = [("alice", A1), ("bob", B1), ("commit",)]
for cut in range(len(log) + 1):
    on_disk = log[:cut]
    disk = {"alice": A0, "bob": B0}
    if ("commit",) in on_disk:
        disk.update(r for r in on_disk if r[0] != "commit")
    assert disk in ({"alice": A0, "bob": B0}, {"alice": A1, "bob": B1})
    assert sum(disk.values()) == A0 + B0
    print("log records on disk", cut, "after restart", disk["alice"], disk["bob"])

# The exchange: Alice has 10 and deposits 5. A row on the ledger page, and her balance page.
OLD, DEP = 10, 5
NEW = OLD + DEP
log = [("row", "Alice", DEP), ("balance", "Alice", NEW), ("commit",)]
for cut in range(len(log) + 1):
    on_disk = log[:cut]
    rows, bal = [], OLD
    if ("commit",) in on_disk:
        rows, bal = [DEP], NEW
    assert bal == OLD + sum(rows)
    print("deposit, log records on disk", cut, "ledger rows", len(rows), "balance", bal)

# A node: one block changes three accounts, saved as one batch with one mark.
BEFORE = {"Alice": 10, "Bob": 5, "V1": 0}
BLOCK = {"Alice": -4, "Bob": 3, "V1": 1}
AFTER = {name: BEFORE[name] + BLOCK[name] for name in BEFORE}
log = [("set", name, AFTER[name]) for name in BLOCK] + [("commit",)]
for cut in range(len(log) + 1):
    state = dict(BEFORE)
    if ("commit",) in log[:cut]:
        state.update((r[1], r[2]) for r in log[:cut] if r[0] == "set")
    assert state in (BEFORE, AFTER), "all of the block, or none"
print("block changes", " ".join(f"{name}:{delta:+d}" for name, delta in BLOCK.items()))
