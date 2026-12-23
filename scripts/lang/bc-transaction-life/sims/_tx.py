"""Shared rules for the bc-transaction-life sims.

next_base_fee follows the reference code in EIP-1559 (integer division, and a rise of at least 1 wei).
effective_tip and settle follow the same reference code. replaces() follows list.Add in go-ethereum
core/txpool/legacypool/list.go with the default PriceBump of 10 (node policy, not a protocol rule).
All prices are in wei.
"""
GWEI = 10**9
ETHER = 10**18
DENOMINATOR = 8          # BASE_FEE_MAX_CHANGE_DENOMINATOR
ELASTICITY = 2           # ELASTICITY_MULTIPLIER: target = limit // 2
TRANSFER_GAS = 21_000    # a plain transfer to an existing account
PRICE_BUMP = 10          # percent, geth default


def next_base_fee(base: int, used: int, limit: int) -> int:
    target = limit // ELASTICITY
    if used == target:
        return base
    if used > target:
        return base + max(base * (used - target) // target // DENOMINATOR, 1)
    return base - base * (target - used) // target // DENOMINATOR


def eligible(tx: dict, base: int) -> bool:
    return tx["max_fee"] >= base


def effective_tip(tx: dict, base: int) -> int:
    assert eligible(tx, base), "a max fee below the base fee cannot be included"
    return min(tx["tip"], tx["max_fee"] - base)


def settle(tx: dict, base: int, gas_used: int) -> dict:
    """What the sender pays for gas_used gas, split into the burn and the proposer's tip."""
    tip = effective_tip(tx, base)
    return {"paid": gas_used * (base + tip), "burned": gas_used * base, "tip": gas_used * tip}


def replaces(old: dict, new: dict) -> bool:
    """geth: same nonce, both caps strictly higher and each at least PRICE_BUMP percent higher."""
    assert old["nonce"] == new["nonce"]
    if old["max_fee"] >= new["max_fee"] or old["tip"] >= new["tip"]:
        return False
    return (new["max_fee"] >= old["max_fee"] * (100 + PRICE_BUMP) // 100
            and new["tip"] >= old["tip"] * (100 + PRICE_BUMP) // 100)


def gwei(x: int) -> str:
    return f"{x / GWEI:.4f}".rstrip("0").rstrip(".")


def ether(x: int) -> str:
    return f"{x / ETHER:.6f}".rstrip("0").rstrip(".")
