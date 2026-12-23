"""Scan every client's filter per update, or look the account up in an index."""
import random

from _facts import CLIENTS

ACCOUNTS = 500
rng = random.Random(7)
watching = [c % ACCOUNTS for c in range(CLIENTS)]
index = {}
for client, account in enumerate(watching):
    index.setdefault(account, []).append(client)

UPDATES = 200
scan_checks = index_checks = 0
for _ in range(UPDATES):
    account = rng.randrange(ACCOUNTS)
    by_scan = [c for c in range(CLIENTS) if watching[c] == account]
    scan_checks += CLIENTS
    by_index = index[account]
    index_checks += len(by_index)
    assert by_scan == by_index

assert scan_checks // UPDATES == 10_000
assert index_checks // UPDATES == 20

print(f"clients {CLIENTS}")
print(f"checks per update scanning {scan_checks // UPDATES}")
print(f"checks per update with index {index_checks // UPDATES}")
