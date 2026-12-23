"""Two toy ledgers that record the same payments: unspent outputs (Bitcoin style) and accounts
(Ethereum style).

Every amount is a whole number of tenths of a coin, so the arithmetic is exact. Signatures are
stood in for by naming who signed; no real cryptography here. figures.py imports this module, so
every amount on the cards comes from here.
"""

# Who holds the key to each address. Alice and Carol use a new address for new money.
OWNER = {"A1": "Alice", "A2": "Alice", "A3": "Alice", "A4": "Alice", "A5": "Alice",
         "B1": "Bob", "C1": "Carol"}

# The unspent outputs before anything happens: note id -> (address, tenths).
NOTES = {"five": ("A1", 50), "two": ("A2", 20), "one": ("A3", 10)}

# A transaction spends whole notes and creates new ones: {new id: (address, tenths)}.
PAY_BOB = {"signer": "Alice", "spend": ["five"], "make": {"bob3": ("B1", 30), "change19": ("A4", 19)}}
PAY_CAROL = {"signer": "Alice", "spend": ["two", "change19"],
             "make": {"carol3": ("C1", 30), "change08": ("A5", 8)}}
FORGOT_CHANGE = {"signer": "Alice", "spend": ["five"], "make": {"bob3": ("B1", 30)}}


class Rejected(Exception):
    pass


def spend(notes, tx):
    """Check a transaction against the unspent set. Returns (new set, fee) or raises Rejected."""
    if len(set(tx["spend"])) != len(tx["spend"]):
        raise Rejected("same note named twice")
    for i in tx["spend"]:
        if i not in notes:
            raise Rejected(f"{i} is not unspent")
        if OWNER[notes[i][0]] != tx["signer"]:
            raise Rejected(f"{i}: wrong signature")
    paid_in = sum(notes[i][1] for i in tx["spend"])
    paid_out = sum(v for _, v in tx["make"].values())
    if paid_out > paid_in:
        raise Rejected("outputs exceed inputs")
    new = {k: v for k, v in notes.items() if k not in tx["spend"]}
    new.update(tx["make"])
    return new, paid_in - paid_out


def balance(notes, person):
    return sum(v for a, v in notes.values() if OWNER[a] == person)


# The account ledger: name -> (balance in tenths, nonce).
ACCOUNTS = {"Alice": (80, 0), "Bob": (0, 0), "Carol": (0, 0)}
SEND_BOB = {"from": "Alice", "to": "Bob", "value": 30, "fee": 1, "nonce": 0}
SEND_CAROL = {"from": "Alice", "to": "Carol", "value": 30, "fee": 1, "nonce": 1}


def transfer(accounts, tx, check_nonce=True):
    """Apply a transfer to the account table, or raise Rejected."""
    bal, nonce = accounts[tx["from"]]
    if check_nonce and tx["nonce"] != nonce:
        raise Rejected(f"nonce {tx['nonce']}, account expects {nonce}")
    cost = tx["value"] + tx["fee"]
    if bal < cost:
        raise Rejected("balance too small")
    new = dict(accounts)
    new[tx["from"]] = (bal - cost, nonce + 1)
    to_bal, to_nonce = new[tx["to"]]
    new[tx["to"]] = (to_bal + tx["value"], to_nonce)
    return new


# The waiting line: Alice's account expects this nonce, and the network sees these in this order.
ORDER_EXPECTS = 2
ORDER_ARRIVALS = [3, 2]


def run_in_order(expects, arrivals):
    """Run each waiting nonce only when the account expects it. Returns (ran, expected next, left)."""
    ran, waiting = [], list(arrivals)
    while expects in waiting:
        waiting.remove(expects)
        ran.append(expects)
        expects += 1
    return ran, expects, waiting


# Two chains where Alice uses the same address. The payment is signed for the first one.
CHAIN_HOME, CHAIN_OTHER = 1, 2

# The contract counter: how many calls the card shows.
VOTE_CALLS = 3


def votes_after(calls):
    """A toy contract keeps one number in storage and adds one on each call."""
    seen = [0]
    for _ in range(calls):
        seen.append(seen[-1] + 1)
    return seen


def coins(tenths):
    """19 -> '1.9', 30 -> '3'."""
    whole, part = divmod(tenths, 10)
    return f"{whole}.{part}" if part else str(whole)


def why_rejected(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except Rejected as e:
        return str(e)
    raise AssertionError("expected a rejection")
