"""How many payouts fit in one transaction: legacy, v0 with a lookup table, and v1."""
from solders.address_lookup_table_account import AddressLookupTableAccount
from solders.message import Message, MessageV0, MessageV1, TransactionConfig
from solders.transaction import VersionedTransaction

from _common import (BLOCKHASH, HOT, MAX_ACCOUNTS, PACKET, V1_MAX, key, memo, pay, payee)

TABLE = key("lookup table").pubkey()


def ixs(n):
    return [pay(payee(i)) for i in range(n)] + [memo()]


def legacy(n):
    return Message.new_with_blockhash(ixs(n), HOT.pubkey(), BLOCKHASH)


def with_table(n):
    table = AddressLookupTableAccount(TABLE, [payee(i) for i in range(n)])
    return MessageV0.try_compile(HOT.pubkey(), ixs(n), [table], BLOCKHASH)


def version_one(n):
    config = TransactionConfig(compute_unit_limit=200_000, loaded_accounts_data_size_limit=65_536)
    return MessageV1.try_compile(HOT.pubkey(), ixs(n), BLOCKHASH, config)


def size(msg):
    return len(bytes(VersionedTransaction(msg, [HOT])))


def most(build, limit):
    """Largest number of payouts whose transaction fits in limit bytes (64 account cap applies too)."""
    n = 0
    while n + 1 + 3 <= MAX_ACCOUNTS and size(build(n + 1)) <= limit:
        n += 1
    return n


print("packet limit", PACKET)
print("one payout legacy", size(legacy(1)))
step = size(legacy(2)) - size(legacy(1))
assert step == 49 == 32 + 17                       # a new address plus one transfer instruction
print("each extra payee legacy", step, "address 32 instruction", step - 32)
L = most(legacy, PACKET)
assert size(legacy(L)) <= PACKET < size(legacy(L + 1))
print("legacy fits", L, "size", size(legacy(L)))
print("legacy next", L + 1, "size", size(legacy(L + 1)), "over by", size(legacy(L + 1)) - PACKET)

m = with_table(L + 1)
assert len(m.account_keys) == 3 and bytes(VersionedTransaction(m, [HOT]))[65] == 0x80
assert len(m.address_table_lookups[0].writable_indexes) == L + 1
T = size(m)
assert T < PACKET
print("table same payout", L + 1, "size", T, "static keys", len(m.account_keys))
tstep = size(with_table(2)) - size(with_table(1))
assert tstep == 18 == 1 + 17
print("each extra payee table", tstep, "index 1 instruction", tstep - 1)
Tm = most(with_table, PACKET)
assert size(with_table(Tm)) <= PACKET < size(with_table(Tm + 1)) and Tm + 3 < MAX_ACCOUNTS
print("table fits", Tm, "size", size(with_table(Tm)))

V = most(version_one, V1_MAX)
assert V + 3 == MAX_ACCOUNTS                        # here the account cap stops it, not the bytes
assert bytes(VersionedTransaction(version_one(V), [HOT]))[0] == 0x81
assert size(version_one(L + 1)) > PACKET
print("v1 limit", V1_MAX, "fits", V, "size", size(version_one(V)), "accounts", V + 3, "cap", MAX_ACCOUNTS)
