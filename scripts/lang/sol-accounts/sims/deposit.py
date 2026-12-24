"""Alice sends 40 USDC to her deposit address: which accounts change (toy model)."""
from _accounts import (ALICE_ATA, DEPOSIT, DEPOSIT_ATA, DEPOSIT_SOL, TOKEN, UNIT, USDC_MINT,
                       Account, SYSTEM, amount, decode_token, start, transfer)

before = start()
after = transfer(before, ALICE_ATA, DEPOSIT_ATA, 40 * UNIT)

changed = [a for a in before if before[a] != after[a]]
assert changed == [ALICE_ATA, DEPOSIT_ATA]  # two token accounts, nothing else
assert after[DEPOSIT] == before[DEPOSIT]  # the watched address is untouched
assert amount(before, ALICE_ATA) == 100 * UNIT and amount(after, ALICE_ATA) == 60 * UNIT
assert amount(before, DEPOSIT_ATA) == 0 and amount(after, DEPOSIT_ATA) == 40 * UNIT

# Three different addresses: the deposit address and two token accounts.
assert len({DEPOSIT, ALICE_ATA, DEPOSIT_ATA}) == 3
# Two different owners on a token account: the program owner and the token owner.
mint, token_owner, _ = decode_token(after[DEPOSIT_ATA].data)
assert after[DEPOSIT_ATA].owner == TOKEN and token_owner == DEPOSIT and mint == USDC_MINT
# The deposit address is a system account: no data, not a program.
assert after[DEPOSIT].owner == SYSTEM and after[DEPOSIT].data == b"" and not after[DEPOSIT].executable


def naive_watch(old, new):
    """Polls the address's lamports only, like a plain balance request."""
    return new[DEPOSIT].lamports - old[DEPOSIT].lamports


def token_watch(old, new, token_accounts):
    return sum(amount(new, a) - amount(old, a) for a in token_accounts)


assert naive_watch(before, after) == 0
assert token_watch(before, after, [DEPOSIT_ATA]) == 40 * UNIT

# Looking for the user as the program owner finds nothing.
assert [a for a, acct in after.items() if acct.owner == DEPOSIT] == []
assert [a for a, acct in after.items() if acct.owner == TOKEN
        and decode_token(acct.data)[1] == DEPOSIT] == [DEPOSIT_ATA]

print("watched_address_lamports_before", before[DEPOSIT].lamports)
print("watched_address_lamports_after", after[DEPOSIT].lamports)
print("alice_usdc", amount(before, ALICE_ATA) // UNIT, amount(after, ALICE_ATA) // UNIT)
print("deposit_usdc", amount(before, DEPOSIT_ATA) // UNIT, amount(after, DEPOSIT_ATA) // UNIT)
print("accounts_changed", len(changed))
print("deposit_address", str(DEPOSIT)[:4], "alice_token_account", str(ALICE_ATA)[:4],
      "deposit_token_account", str(DEPOSIT_ATA)[:4])
