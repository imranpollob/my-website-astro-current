"""Where the transfer rules live: a lending contract on a public chain, and a plain copy of a ruled token."""
from _link import Ledger, Link, Refused, bank_ledger


def attempt(label, fn):
    try:
        fn()
    except Refused as e:
        print(f"{label:<52} refused: {e}")
        return False
    print(f"{label:<52} allowed")
    return True


print("Issued on the public chain, with a list of approved addresses (toy)")
fund = Ledger("fund token on Ethereum", allowed=["alice", "approved-buyer"])
fund.bal["alice"] = 100
assert not attempt("Alice deposits 40 units into the lending contract", lambda: fund.transfer("alice", "lender", 40))
assert fund.of("alice") == 100 and fund.of("lender") == 0
fund.allowed.add("lender")
assert attempt("the issuer approves the lending contract, then retry", lambda: fund.transfer("alice", "lender", 40))
assert (fund.of("alice"), fund.of("lender")) == (60, 40)
assert not attempt("the lender sells to an unapproved buyer", lambda: fund.transfer("lender", "stranger", 40))
assert attempt("the lender sells to an approved buyer", lambda: fund.transfer("lender", "approved-buyer", 40))

print()
print("A plain copy minted by a keeper (no list on the public side)")
link = Link(bank_ledger("bob"), Ledger("plain copy"))
link.deliver(link.lock("alice", 40, "msg-1"))
assert not attempt("Bank A ledger: Alice sends Mallory 10 units", lambda: link.home.transfer("alice", "mallory", 10))
assert attempt("public chain: Alice sends Mallory 10 copies", lambda: link.public.transfer("alice", "mallory", 10))
assert link.public.of("mallory") == 10
link.home.frozen.add("alice")
assert not attempt("Bank A freezes Alice; Alice moves units at home", lambda: link.home.transfer("alice", "bob", 1))
assert attempt("Alice moves copies on the public chain", lambda: link.public.transfer("alice", "mallory", 10))
assert link.public.of("mallory") == 20

print()
print("The copy with its own list and its own freeze")
link = Link(bank_ledger("bob"), Ledger("ruled copy", allowed=["alice", "bob"]))
link.deliver(link.lock("alice", 40, "msg-1"))
assert not attempt("public chain: Alice sends Mallory 10 copies", lambda: link.public.transfer("alice", "mallory", 10))
link.home.frozen.add("alice")
link.public.frozen.add("alice")
assert not attempt("freeze sent to both ledgers, Alice tries to move", lambda: link.public.transfer("alice", "bob", 10))
assert link.public.of("mallory") == 0 and link.public.of("alice") == 40
