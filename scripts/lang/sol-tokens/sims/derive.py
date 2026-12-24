"""The associated token account address: a test vector, the bump search, the off-curve rule."""
from solders.pubkey import Pubkey
from solders.token.associated import get_associated_token_address

from _tokens import *

# 1. The hand-written SHA-256 matches solders and a real mainnet account.
value = pinned("rpc_usdc_token_account.json")["value"]
info = value["data"]["parsed"]["info"]
owner = Pubkey.from_string(info["owner"])
assert value["owner"] == str(TOKEN) and info["mint"] == str(USDC_MINT)
assert value["data"]["parsed"]["type"] == "account" and value["space"] == TOKEN_LEN
by_hand = ata(owner, USDC_MINT)
found, bump = Pubkey.find_program_address(seeds(owner, USDC_MINT), ATA_PROGRAM)
helper = get_associated_token_address(owner, USDC_MINT)
assert str(by_hand) == str(found) == str(helper) == VECTOR_ACCOUNT
print("vector: hand hash, solders and mainnet agree on", VECTOR_ACCOUNT)

# 2. The mint: a mint account of the Token program, six decimals, two authorities.
mint = pinned("rpc_usdc_mint.json")["value"]
m = mint["data"]["parsed"]["info"]
assert mint["owner"] == str(TOKEN) and mint["data"]["parsed"]["type"] == "mint"
assert m["decimals"] == 6 and UNIT == 10 ** m["decimals"]
assert m["mintAuthority"] and m["freezeAuthority"]
print("usdc mint: decimals", m["decimals"], "owner Token program")

# 3. Bob's deposit address: the first bump lands on the curve, the next does not.
tries, address, bump = search(BOB_DEPOSIT, USDC_MINT)
assert [(b, c) for b, _, c in tries] == [(255, True), (254, False)]
assert address == get_associated_token_address(BOB_DEPOSIT, USDC_MINT)
assert BOB_DEPOSIT.is_on_curve() and not address.is_on_curve()
for b, a, on in tries:
    print("bump", b, short(a), "on curve" if on else "off curve")

# 4. Same inputs, same address. Change any one input and the address changes.
assert ata(BOB_DEPOSIT, USDC_MINT) == address
other_owner = ata(ALICE_DEPOSIT, USDC_MINT)
other_mint = ata(BOB_DEPOSIT, toy_key("some other mint"))
wrong_program = ata(BOB_DEPOSIT, USDC_MINT, TOKEN_2022)
assert len({address, other_owner, other_mint, wrong_program}) == 4
assert wrong_program == get_associated_token_address(BOB_DEPOSIT, USDC_MINT, TOKEN_2022)
print("bob deposit", short(BOB_DEPOSIT), "usdc account", short(address))
print("alice deposit", short(ALICE_DEPOSIT), "usdc account", short(other_owner))
print("same owner and mint, wrong token program:", short(wrong_program))
