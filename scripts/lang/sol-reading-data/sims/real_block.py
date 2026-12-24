"""Facts the cards state about the pinned mainnet block."""
from _deposits import SLOT, USDC, ata, balances, changes, deposits, keys, load, usdc

size, block = load()
txs = block["transactions"]
assert block["parentSlot"] == SLOT - 1


def touches(t):
    return bool(balances(t, "pre") or balances(t, "post"))


failed = [t for t in txs if t["meta"]["err"] is not None]
token = [t for t in txs if touches(t)]
token_failed = [t for t in token if t["meta"]["err"] is not None]
print("response_bytes", size)
print("transactions", len(txs))
print("failed", len(failed))
print("usdc_transactions", len(token))
print("usdc_failed", len(token_failed))
assert (size, len(txs), len(failed), len(token), len(token_failed)) == (1300601, 338, 58, 19, 6)

# every failed transaction paid a fee, and no token balance (any mint) moved
for t in failed:
    m = t["meta"]
    assert m["fee"] > 0
    assert m["preBalances"][0] - m["postBalances"][0] == m["fee"]  # the fee payer is account 0
    assert m["preTokenBalances"] == m["postTokenBalances"]
print("failed_that_paid_a_fee", len(failed))
print("failed_that_moved_a_token", 0)

for t in token:
    for when in ("pre", "post"):
        for b in t["meta"][when + "TokenBalances"]:
            if b["mint"] == USDC:
                assert b["uiTokenAmount"]["decimals"] == 6

# accounts that exist only after the transaction
new = [(n, i) for n, t in enumerate(txs) if t["meta"]["err"] is None and touches(t)
       for i in balances(t, "post") if i not in balances(t, "pre")]
print("new_token_accounts", len(new))
assert len(new) == 1

# a position that is past the keys written in the message: it came from a lookup table
past = []
for t in token:
    static = [k for k in t["transaction"]["accountKeys"] if k["source"] == "transaction"]
    for i in set(balances(t, "pre")) | set(balances(t, "post")):
        if i >= len(static):
            past.append((i, len(static), len(keys(t))))
print("lookup_position message_accounts all_accounts", *past[0])
assert past == [(25, 21, 39)]

# pretend the exchange owns the receivers of the first three successful deposits of
# one USDC or more into associated token accounts
owners = []
for t in txs:
    if t["meta"]["err"] is not None or len(owners) == 3:
        continue
    k = keys(t)
    for b in t["meta"]["postTokenBalances"]:
        owner = b.get("owner")
        if b["mint"] != USDC or not owner or len(owners) == 3:
            continue
        address = k[b["accountIndex"]]
        if address == ata(owner) and changes(t)[address] >= 1_000_000:
            owners.append(owner)
watched = {ata(o) for o in owners}
found = deposits(block, watched)
for _, account, amount in found:
    print("deposit", account[:6], usdc(amount))
assert len(found) == 3 and {a for _, a, _ in found} == watched
assert [usdc(a) for _, _, a in found] == ["1.452555", "177.875309", "100.721111"]

# a token account that shows up only in failed transactions yields nothing
victim = next(a for a in changes(token_failed[0]))
assert all(t["meta"]["err"] is not None for t in txs if victim in keys(t) and touches(t))
assert deposits(block, {victim}) == []
print("failed_only_account_deposits", 0)
