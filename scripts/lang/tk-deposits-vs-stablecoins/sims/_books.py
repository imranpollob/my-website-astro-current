"""A toy set of balance sheets: Alice's company, Bob, two banks, a central bank and a stablecoin issuer.

Amounts are in thousands of dollars. Every sheet is (assets, debts); what is left over is its own equity.
The two payment designs follow BIS Bulletin 73 (burn and issue, settled in central bank money, against a
token that passes from holder to holder). This is a toy, not any bank's system.
"""
import copy

PAY = 40
INSURED_LIMIT = 250          # 12 USC 1821(a)(1)(E): standard maximum deposit insurance amount, 250,000 dollars
BIG = 1000                   # the company balance on the insurance card, in thousands


def start():
    """Bank books before anything happens. Alice's company has 100 at Bank A, Bob has 10 at Bank B."""
    return {
        "A": {"owns": {"cbm": 50, "loans": 150}, "owes": {"alice": 100, "others": 80}},
        "B": {"owns": {"cbm": 50, "loans": 150}, "owes": {"bob": 10, "others": 170}},
        "C": {"owns": {"bonds": 100}, "owes": {"A": 50, "B": 50}},          # central bank
        "I": {"owns": {}, "owes": {}},                                      # stablecoin issuer
        "coins": {},                                                        # who holds the issuer's coins
    }


def side(sheet, key):
    return sum(sheet[key].values())


def equity(sheet):
    return side(sheet, "owns") - side(sheet, "owes")


def add(entry, name, amount):
    entry[name] = entry.get(name, 0) + amount
    assert entry[name] >= 0, (name, entry[name])


def check(w, equities):
    """Every sheet balances (assets = debts + equity) and no payment changed anyone's equity."""
    for name, eq in equities.items():
        s = w[name]
        assert side(s, "owns") == side(s, "owes") + eq, (name, s)
    # the central bank's debts to the banks are the banks' central bank money
    for b in "AB":
        assert w["C"]["owes"][b] == w[b]["owns"]["cbm"], b
    # the issuer owes exactly the coins that are out
    assert side(w["I"], "owes") == sum(w["coins"].values())


def equities(w):
    return {k: equity(w[k]) for k in "ABCI"}


def settle(w, frm, to, amount):
    """Move central bank money from one bank to another."""
    add(w["C"]["owes"], frm, -amount)
    add(w["C"]["owes"], to, amount)
    add(w[frm]["owns"], "cbm", -amount)
    add(w[to]["owns"], "cbm", amount)


def deposit_pay(w, amount=PAY, settled=True):
    """Burn at Bank A, issue at Bank B, settle between the banks."""
    w = copy.deepcopy(w)
    add(w["A"]["owes"], "alice", -amount)
    add(w["B"]["owes"], "bob", amount)
    if settled:
        settle(w, "A", "B", amount)
    else:                                    # the trap: B's books only balance if A owes B
        add(w["B"]["owns"], "claim_on_A", amount)
        add(w["A"]["owes"], "bank_B", amount)
    return w


def same_bank_pay(w, amount=PAY):
    """Both customers bank at Bank A: only the names on the debts change."""
    w = copy.deepcopy(w)
    add(w["A"]["owes"], "alice", -amount)
    add(w["A"]["owes"], "bob_at_A", amount)
    return w


def buy_coins(w, amount=100):
    """Alice's deposit becomes the issuer's deposit, and the issuer mints coins to her."""
    w = copy.deepcopy(w)
    add(w["A"]["owes"], "alice", -amount)
    add(w["A"]["owes"], "issuer", amount)
    add(w["I"]["owns"], "deposit_at_A", amount)
    add(w["I"]["owes"], "coins", amount)
    add(w["coins"], "alice", amount)
    return w


def coin_pay(w, amount=PAY):
    """The token changes hands. Nobody else writes anything."""
    w = copy.deepcopy(w)
    add(w["coins"], "alice", -amount)
    add(w["coins"], "bob", amount)
    return w


def redeem(w, amount=PAY):
    """Bob returns coins; the issuer burns them and pays from its reserve into Bank B."""
    w = copy.deepcopy(w)
    add(w["coins"], "bob", -amount)
    add(w["I"]["owes"], "coins", -amount)
    add(w["I"]["owns"], "deposit_at_A", -amount)
    add(w["A"]["owes"], "issuer", -amount)
    add(w["B"]["owes"], "bob", amount)
    settle(w, "A", "B", amount)
    return w


def uninsured(balance, limit=INSURED_LIMIT):
    """Toy: one owner, one bank, one ownership category."""
    return balance - min(balance, limit)


def customer_deposits(w):
    return sum(w[b]["owes"][k] for b in "AB" for k in w[b]["owes"] if not k.startswith("bank_"))
