"""The account list is enforced: a toy runtime. An instruction can use only listed accounts, and may
change only those listed as writable. A break fails the whole transaction, and the fee is still taken.
Rules: Solana docs, transaction structure, account modification rules and the transaction pipeline."""


class Fail(Exception):
    pass


def run(state, listed, ops, fee_payer="mallory", fee=1):
    """listed: dict account -> writable. ops: (account, delta) changes the program tries."""
    state = dict(state)
    state[fee_payer] -= fee                                            # the fee is collected first
    draft = dict(state)
    try:
        for account, delta in ops:
            if account not in listed:
                raise Fail(f"{account} is not listed")
            if not listed[account]:
                raise Fail(f"{account} is read only")
            draft[account] += delta
    except Fail as e:
        return state, str(e)
    return draft, "ok"


START = dict(mallory=10, shop=0, carol=5)
PAY = 2
pay = [("mallory", -PAY), ("shop", PAY)]
honest, res = run(START, dict(mallory=True, shop=True), pay)
assert res == "ok" and honest == dict(mallory=7, shop=2, carol=5)
lied, res = run(START, dict(mallory=True, shop=False), pay)            # shop marked read only
assert res == "shop is read only" and lied == dict(mallory=9, shop=0, carol=5)
sneak, res = run(START, dict(mallory=True, shop=True), pay + [("carol", -1)])
assert res == "carol is not listed" and sneak == dict(mallory=9, shop=0, carol=5)
print(f"start mallory {START['mallory']} pay {PAY}")
print(f"honest ok shop {honest['shop']} mallory {honest['mallory']}")
print(f"read_only_lie failed shop {lied['shop']} mallory {lied['mallory']} fee_taken 1")
