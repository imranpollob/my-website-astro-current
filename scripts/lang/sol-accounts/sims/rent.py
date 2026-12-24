"""The rent-exempt minimum: the documented formula against what mainnet answered."""
import base64

from _accounts import OVERHEAD, RATE, TOKEN, TOKEN_LEN, USDC_MINT, minimum_balance, pinned

# The formula reproduces the three answers the RPC node gave.
for size in (0, 82, TOKEN_LEN):
    assert minimum_balance(size) == pinned(f"rpc_min_{size}.json"), size
assert RATE == 2575

# The mint is a real account: owned by the Token program, 82 bytes, 6 decimals.
mint = pinned("rpc_usdc_mint.json")["value"]
data = base64.b64decode(mint["data"][0])
assert mint["owner"] == str(TOKEN) and len(data) == 82 and data[44] == 6 and not mint["executable"]
assert mint["lamports"] >= minimum_balance(82)  # the minimum is a floor, not the balance

# SIMD-0437's schedule of cuts, from the starting rate of 6960 lamports per byte.
STEPS = [6960, 6333, 5080, 2575, 1322, 696]
assert RATE == STEPS[3]
assert RATE < STEPS[0] / 2  # "cut by more than half" so far

print("rate_lamports_per_byte", RATE)
print("overhead_bytes", OVERHEAD)
print("wallet_0_bytes", minimum_balance(0))
print("token_account_165_bytes", minimum_balance(TOKEN_LEN))
print("steps", " ".join(map(str, STEPS)))
