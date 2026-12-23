"""Toy lock-and-mint bridge: what a forged message does to honest users."""

vault = 0          # coins locked on chain A
wrapped = {}       # wrapped coins held on chain B


def lock(who, n):
    """An honest deposit: lock on A, mint the same amount on B."""
    global vault
    vault += n
    wrapped[who] = wrapped.get(who, 0) + n


def forged_mint(who, n):
    """A message the bridge wrongly accepts: mint with nothing locked."""
    wrapped[who] = wrapped.get(who, 0) + n


def redeem(who, n):
    """Burn on B, release from the vault on A."""
    global vault
    if wrapped.get(who, 0) < n or vault < n:
        return False
    wrapped[who] -= n
    vault -= n
    return True


for who, n in (("alice", 4), ("bob", 3), ("carol", 3)):
    lock(who, n)
assert vault == sum(wrapped.values()) == 10
print("locked alice 4 bob 3 carol 3 vault", vault, "wrapped", sum(wrapped.values()))

forged_mint("mallory", 8)
assert vault == 10 and sum(wrapped.values()) == 18
print("forged mallory 8 vault", vault, "wrapped", sum(wrapped.values()))

assert redeem("mallory", 8)
assert vault == 2 and sum(wrapped.values()) == 10
print("mallory redeems 8 vault", vault, "wrapped", sum(wrapped.values()))

before = wrapped["alice"]
assert not redeem("alice", 4)          # Alice's wallet was never touched
assert wrapped["alice"] == before == 4
print("alice redeems 4 refused vault", vault, "alice still holds", wrapped["alice"])
