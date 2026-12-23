"""Toy sequencer: the same transactions, different orders, different winners. Labelled "toy" on the cards."""

# one ticket is left; both ask for it. (sender, arrival number, tip)
ASKS = [("Alice", 1, 1), ("Bob", 2, 3)]

RULES = {
    "first_come": lambda t: t[1],
    "highest_tip": lambda t: (-t[2], t[1]),
}


def line_up(rule):
    return [t[0] for t in sorted(ASKS, key=RULES[rule])]


# a toy market: each buy lifts the price by one coin, each sale lowers it by one and pays the lower price
START = 10


def market(orders):
    price, paid, got = START, {}, {}
    for who, side in orders:
        if side == "buy":
            paid[who] = paid.get(who, 0) + price
            price += 1
        else:
            price -= 1
            got[who] = got.get(who, 0) + price
    return paid, got


if __name__ == "__main__":
    for rule in RULES:
        line = line_up(rule)
        print("rule", rule, "line", " ".join(line), "ticket", line[0])
    assert line_up("first_come")[0] == "Alice" and line_up("highest_tip")[0] == "Bob"
    print("tips", " ".join(f"{w} {t}" for w, _, t in ASKS))

    fair, _ = market([("Alice", "buy")])
    paid, got = market([("Mallory", "buy"), ("Alice", "buy"), ("Mallory", "sell")])
    profit = got["Mallory"] - paid["Mallory"]
    assert (fair["Alice"], paid["Mallory"], paid["Alice"], got["Mallory"], profit) == (10, 10, 11, 11, 1)
    print("fair Alice", fair["Alice"])
    print("sandwich Mallory_pays", paid["Mallory"], "Alice_pays", paid["Alice"], "Mallory_gets", got["Mallory"], "profit", profit)
