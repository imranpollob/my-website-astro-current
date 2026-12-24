"""Deposits, withdrawals and the traps, on the toy ledger."""
from _tokens import *

R = {}  # numbers the figures show

L = Ledger()
L.add_mint(USDC_MINT)
BOB_OUT = ata(BOB, USDC_MINT)  # Bob's own wallet, outside the exchange
HOT = toy_key("exchange hot wallet")
HOT_ATA = ata(HOT, USDC_MINT)
MALLORY = toy_key("mallory wallet")
for who in (ALICE, BOB, HOT):
    L.sol[who] = 10 * RENT_165
L.create_ata(BOB, BOB, USDC_MINT)
L.mint_to(BOB_OUT, 100 * UNIT)
L.create_ata(HOT, HOT, USDC_MINT)
L.mint_to(HOT_ATA, 1000 * UNIT)

# 1. The watcher derives one address per user, with no lookup, before any account exists.
index = {ata(w, USDC_MINT): user for user, w in (("alice", ALICE_DEPOSIT), ("bob", BOB_DEPOSIT))}
BOB_IN = ata(BOB_DEPOSIT, USDC_MINT)
assert index[BOB_IN] == "bob" and BOB_IN not in L.accounts

# 2. Bob's first deposit: create if missing, then transfer, in one transaction.
sent = 25 * UNIT
L.transaction([
    lambda l: l.create_ata(BOB, BOB_DEPOSIT, USDC_MINT),
    lambda l: l.transfer_checked(BOB, BOB_OUT, BOB_IN, USDC_MINT, sent, 6),
])
assert L.accounts[BOB_IN].amount == sent and L.accounts[BOB_OUT].amount == 75 * UNIT
assert L.sol[BOB] == 10 * RENT_165 - 2 * RENT_165
R.update(bob_before=100, bob_after=L.accounts[BOB_OUT].amount // UNIT, deposit=sent // UNIT)
print("first deposit: index says", index[BOB_IN], "amount", L.accounts[BOB_IN].amount // UNIT)

# 3. All or nothing: a failing transfer also undoes the create.
fresh = toy_key("a third user")
before = L.sol[BOB]
try:
    L.transaction([
        lambda l: l.create_ata(BOB, fresh, USDC_MINT),
        lambda l: l.transfer_checked(BOB, BOB_OUT, ata(fresh, USDC_MINT), USDC_MINT, 999 * UNIT, 6),
    ])
    raise AssertionError("should have failed")
except Refused:
    assert ata(fresh, USDC_MINT) not in L.accounts and L.sol[BOB] == before
print("failed transfer: the new account is undone too")

# 4. Create is safe to repeat, and each owner and mint has its own balance.
assert L.create_ata(BOB, BOB_DEPOSIT, USDC_MINT) == BOB_IN and L.accounts[BOB_IN].amount == sent
assert L.total(USDC_MINT) == L.mints[USDC_MINT].supply

# 5. Withdrawal: a wallet address is not a token account, so the transfer is refused.
try:
    L.transfer_checked(HOT, HOT_ATA, ALICE, USDC_MINT, 25 * UNIT, 6)
    raise AssertionError("should have failed")
except Refused as e:
    assert str(e) == "not a token account" and L.accounts[HOT_ATA].amount == 1000 * UNIT
ALICE_OUT = ata(ALICE, USDC_MINT)
L.transaction([
    lambda l: l.create_ata(HOT, ALICE, USDC_MINT),
    lambda l: l.transfer_checked(HOT, HOT_ATA, ALICE_OUT, USDC_MINT, 25 * UNIT, 6),
])
assert L.accounts[ALICE_OUT].amount == 25 * UNIT
R.update(withdrawal=L.accounts[ALICE_OUT].amount // UNIT, hot_before=1000, hot_after=L.accounts[HOT_ATA].amount // UNIT)
assert R["hot_after"] == R["hot_before"] - R["withdrawal"]
print("withdrawal: wallet address refused, derived account accepted")

# 6. A second token account for the same owner and mint: an address list misses it.
side = toy_key("a second token account")
L.accounts[side] = TokenAccount(USDC_MINT, BOB_DEPOSIT, 0, RENT_165)
L.transfer_checked(BOB, BOB_OUT, side, USDC_MINT, 10 * UNIT, 6)
by_address = sum(a.amount for k, a in L.accounts.items() if k in index)
users = {BOB_DEPOSIT: "bob", ALICE_DEPOSIT: "alice"}
by_owner = sum(a.amount for a in L.accounts.values() if a.owner in users and a.mint == USDC_MINT)
assert side not in index and by_address == 25 * UNIT and by_owner == 35 * UNIT
R.update(side=10, by_address=by_address // UNIT, by_owner=by_owner // UNIT, side_key=side)
assert L.accounts[side].amount == R["side"] * UNIT
print("watch by address:", by_address // UNIT, " match owner and mint:", by_owner // UNIT)

# 7. Farming: the exchange pays to create, the new owner empties, closes and keeps the deposit.
L.sol[HOT] = 100 * RENT_165
L.sol[MALLORY] = 0
M_ATA = ata(MALLORY, USDC_MINT)
M_SIDE = toy_key("mallory second account")
L.accounts[M_SIDE] = TokenAccount(USDC_MINT, MALLORY, 0, RENT_165)
ROUNDS = 3
spent = L.sol[HOT]
for _ in range(ROUNDS):
    L.create_ata(HOT, MALLORY, USDC_MINT)
    L.transfer_checked(HOT, HOT_ATA, M_ATA, USDC_MINT, UNIT, 6)
    L.transfer_checked(MALLORY, M_ATA, M_SIDE, USDC_MINT, UNIT, 6)  # move it out first
    L.close(MALLORY, M_ATA, MALLORY)
assert spent - L.sol[HOT] == ROUNDS * RENT_165 == L.sol[MALLORY]
assert L.accounts[M_SIDE].amount == ROUNDS * UNIT
R.update(rounds=ROUNDS, farmed=L.sol[MALLORY])
print("after", ROUNDS, "rounds: exchange paid", ROUNDS * RENT_165, "mallory holds", L.sol[MALLORY])

# 8. One account per owner and mint: two mints, three accounts, and the supply adds up.
T = Ledger()
TOY_MINT = toy_key("a toy second token")
T.add_mint(USDC_MINT)
T.add_mint(TOY_MINT)
rows = [(ALICE, USDC_MINT, 60), (BOB, USDC_MINT, 100), (ALICE, TOY_MINT, 5)]
for who, mint, n in rows:
    T.sol[who] = 10 * RENT_165
    T.mint_to(T.create_ata(who, who, mint), n * UNIT)
assert len(T.accounts) == 3
assert T.total(USDC_MINT) == T.mints[USDC_MINT].supply == 160 * UNIT
assert T.total(TOY_MINT) == T.mints[TOY_MINT].supply == 5 * UNIT
R.update(alice_usdc=60, bob_usdc=100, alice_toy=5)
print("three accounts: supply of each mint is the sum of its balances")

# 9. The storage deposit, from the pinned RPC reply.
assert RENT_165 == 754475
print("storage deposit for", TOKEN_LEN, "bytes:", RENT_165, "lamports =", f"{RENT_165 / 10 ** 9:.9f}", "SOL")
