"""Compare the ledger's lines for the bank with the bank's own statement. Toy data, from the bank's side."""
ledger = {"dep-1": 100, "dep-2": 50, "out-3": -30, "out-4": -20}
bank = {"dep-1": 100, "dep-2": 50, "out-3": -30, "out-4": -25, "dep-5": 40}
rows = sorted(set(ledger) | set(bank), key=lambda r: int(r.split("-")[1]))
flags = []
for ref in rows:
    a, b = ledger.get(ref), bank.get(ref)
    verdict = "match" if a == b else ("only-bank" if a is None else "only-ledger" if b is None else "differs")
    if verdict != "match":
        flags.append(ref)
    print(f"row {ref} ledger {'-' if a is None else f'{a:+d}'} bank {'-' if b is None else f'{b:+d}'} {verdict}")
assert flags == ["out-4", "dep-5"]
print(f"flagged {len(flags)} of {len(rows)}")
