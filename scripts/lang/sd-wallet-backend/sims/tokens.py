"""Token list filter and totals: trust the contract address, not the name. All values are made up."""
LIST = {  # (chain, contract) -> (symbol, price in toy dollars, price age in seconds)
    ("ethereum", "0xAAA1"): ("USDX", 1.00, 2),
    ("ethereum", "0xBBB2"): ("GOLDY", 4.00, 900),
}
HOLDINGS = [  # (chain, contract, the symbol the contract claims, amount)
    ("ethereum", "0xAAA1", "USDX", 50),
    ("ethereum", "0xBBB2", "GOLDY", 2),
    ("ethereum", "0xF4CE", "USDX", 1_000_000),     # same name, another contract
    ("ethereum", "0xDDD4", "FREE-GIFT", 777),      # an airdrop nobody asked for
]
OLD_AFTER = 60

shown, hidden, total = [], [], 0.0
for chain, addr, claimed, amount in HOLDINGS:
    if (chain, addr) not in LIST:
        hidden.append((addr, claimed, amount))
        continue
    symbol, price, age = LIST[(chain, addr)]
    value = amount * price
    total += value
    shown.append((addr, symbol, amount, value, age > OLD_AFTER, price))

assert [s[0] for s in shown] == ["0xAAA1", "0xBBB2"]
assert [h[0] for h in hidden] == ["0xF4CE", "0xDDD4"]
assert total == 58.0
assert [s[4] for s in shown] == [False, True]
for a, s, n, v, old, p in shown:
    print(f"shown {a} {s} {n} value {v:.0f}{' price old' if old else ''}")
    print(f"price {s} {p:.0f}")
for a, s, n in hidden:
    print(f"hidden {a} {s} {n}")
print(f"total {total:.0f}")
