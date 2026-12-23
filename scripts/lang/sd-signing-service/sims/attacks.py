"""Mallory controls the withdrawal service, and so also its request key."""
from _policy import COIN, DAY_CAP, HOUR_CAP, NEW_ADDRESS_WAIT, RawSigner, Signer, request

HOT = 2000 * COIN
T0 = 10 * NEW_ADDRESS_WAIT

# 1. the first design: one signature takes the whole hot wallet
raw = RawSigner()
taken = raw.sign(HOT, "mallory")
assert taken == HOT and raw.signed == 1
print(f"raw signer: {taken // COIN} coins in {raw.signed} signature")

# 2. a hardware module with no policy signs the same thing: the key stays in, the money leaves
assert RawSigner().sign(HOT, "mallory") == HOT


def attack(signer, accounts, amount, count, start=T0, spacing=1):
    signed = held = refused = 0
    for i in range(count):
        who, addr = accounts[i % len(accounts)]
        d = signer.submit(start + i * spacing, request(f"m{i}", who, amount, addr))
        signed += amount if d == "signed" else 0
        held += d == "held"
        refused += d == "refused"
    return signed, held, refused


# 3. an address that was never saved is refused
s = Signer({})
assert attack(s, [("mallory", "new-address")], 10 * COIN, 200) == (0, 0, 200)
print("unsaved address: refused 200 of 200")

# 4. Mallory saved an address weeks ago, like any customer. Only a per-request limit:
one = [("m0", "addr0")]
saved = {k: 0 for k in one}
got, held, _ = attack(Signer(saved, hour_cap=None, day_cap=None), one, 10 * COIN, 200)
assert got == HOT and held == 0
print(f"limit only: {got // COIN} coins in 200 payments of 10")

# 5. a cap per address is beaten by opening many accounts
many = [(f"m{i}", f"addr{i}") for i in range(100)]
saved_many = {k: 0 for k in many}
got, held, _ = attack(Signer(saved_many, hour_cap=None, day_cap=None, per_address_cap=20 * COIN), many, 10 * COIN, 200)
assert got == HOT and held == 0
print(f"cap per address, 100 accounts: {got // COIN} coins")

# 6. a cap on the total
s = Signer(saved_many)
got, held, _ = attack(s, many, 10 * COIN, 200)
assert got == HOUR_CAP and held == 185
print(f"cap on the total: {got // COIN} coins signed, {held} held")

# 7. staying under the hourly cap all day runs into the daily cap
s = Signer(saved_many)
got, held, _ = attack(s, many, 10 * COIN, 24 * 15, spacing=240)
assert got == DAY_CAP and held > 0
print(f"slow drain over a day: {got // COIN} coins signed")
