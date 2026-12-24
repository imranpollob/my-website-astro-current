"""The owner rule and a fake token account (toy model of the documented rules)."""
from _accounts import (ALICE, ALICE_ATA, DEPOSIT, DEPOSIT_ATA, TOKEN, UNIT, USDC_MINT,
                       Account, Rejected, amount, decode_token, run, start, token_data, toy_key)

MALLORY_PROGRAM = toy_key("mallory program")
accounts = start()
target = accounts[ALICE_ATA]


def refused(program, writes):
    try:
        run(accounts, program, writes)
    except Rejected as e:
        return str(e)
    return None


rich = token_data(USDC_MINT, ALICE, 1_000_000 * UNIT)
assert refused(MALLORY_PROGRAM, [(ALICE_ATA, "data", rich)]) == "ExternalAccountDataModified"
assert refused(MALLORY_PROGRAM, [(ALICE_ATA, "lamports", 0)]) == "ExternalAccountLamportSpend"
assert amount(accounts, ALICE_ATA) == 100 * UNIT  # nothing changed
# All or nothing: a good write before a bad one is undone too.
assert refused(MALLORY_PROGRAM, [(ALICE_ATA, "lamports", target.lamports + 1),
                                 (ALICE_ATA, "data", rich)]) == "ExternalAccountDataModified"
# The owner program may write, and anyone may add lamports.
assert refused(TOKEN, [(ALICE_ATA, "data", token_data(USDC_MINT, ALICE, 99 * UNIT))]) is None
gift = run(accounts, MALLORY_PROGRAM, [(ALICE_ATA, "lamports", target.lamports + 5)])
assert gift[ALICE_ATA].lamports == target.lamports + 5

# A fake: Mallory's own program owns an account whose bytes look like a USDC balance.
FAKE = toy_key("mallory fake account")
accounts[FAKE] = Account(target.lamports, token_data(USDC_MINT, DEPOSIT, 1_000_000 * UNIT), MALLORY_PROGRAM)


def reads_bytes_only(address):
    mint, owner, units = decode_token(accounts[address].data)
    return units if (mint, owner) == (USDC_MINT, DEPOSIT) else None


def checked(address):
    if accounts[address].owner != TOKEN:  # 1. program owner
        return "program owner"
    mint, owner, _ = decode_token(accounts[address].data)
    if mint != USDC_MINT:  # 2. mint
        return "mint"
    if owner != DEPOSIT:  # 3. token owner
        return "token owner"
    return "ok"


assert reads_bytes_only(FAKE) == 1_000_000 * UNIT  # fooled
assert checked(FAKE) == "program owner"
assert checked(DEPOSIT_ATA) == "ok"
assert checked(ALICE_ATA) == "token owner"

print("non_owner_data_write", "ExternalAccountDataModified")
print("non_owner_debit", "ExternalAccountLamportSpend")
print("fake_reader_sees_usdc", reads_bytes_only(FAKE) // UNIT)
print("fake_stopped_at", checked(FAKE).replace(" ", "_"))
