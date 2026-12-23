"""Constants and formulas ported from the Ethereum consensus specs (mainnet preset, Electra rules,
live under Fulu). The network size and our fleet are made up for the example."""
from math import isqrt

GWEI = 10**9
INCREMENT = GWEI                        # EFFECTIVE_BALANCE_INCREMENT
STAKE = 32 * GWEI                       # one validator in our fleet
SLOT_SECONDS = 12                       # SLOT_DURATION_MS 12000
SLOTS_PER_EPOCH = 32
EPOCH_SECONDS = SLOT_SECONDS * SLOTS_PER_EPOCH
SLASHINGS_VECTOR = 2**13                # EPOCHS_PER_SLASHINGS_VECTOR
SLASH_QUOTIENT = 4096                   # MIN_SLASHING_PENALTY_QUOTIENT_ELECTRA
MULTIPLIER = 3                          # PROPORTIONAL_SLASHING_MULTIPLIER_BELLATRIX
BASE_REWARD_FACTOR = 64
SOURCE, TARGET, HEAD, DENOMINATOR = 14, 26, 14, 64

# made up for the example
NETWORK_ETH = 35_000_000                # all ether staked, everyone together
FLEET = 10_000                          # our validators
TOTAL = NETWORK_ETH * GWEI


def base_reward() -> int:
    """altair get_base_reward for 32 ETH."""
    return (STAKE // INCREMENT) * (INCREMENT * BASE_REWARD_FACTOR // isqrt(TOTAL))


def offline_penalty() -> int:
    """altair get_flag_index_deltas: a missed source and target are charged, a missed head is not."""
    base = base_reward()
    return base * SOURCE // DENOMINATOR + base * TARGET // DENOMINATOR


def missed_reward() -> int:
    """What a validator voting on time would have earned, with everyone else voting."""
    base = base_reward()
    return sum(base * w // DENOMINATOR for w in (SOURCE, TARGET, HEAD))


def behind_per_epoch() -> int:
    """How far an offline validator falls behind a working one in one epoch."""
    return offline_penalty() + missed_reward()


def first_cut() -> int:
    """electra slash_validator."""
    return STAKE // SLASH_QUOTIENT


def correlation(slashed_sum: int) -> int:
    """electra process_slashings for one 32 ETH validator, integer for integer."""
    adjusted = min(slashed_sum * MULTIPLIER, TOTAL)
    per_increment = adjusted // (TOTAL // INCREMENT)
    return per_increment * (STAKE // INCREMENT)


def slashed_behind(slashed_sum: int) -> int:
    """One slashed validator against a working one: both cuts, then charged like an offline
    validator until it can withdraw (get_eligible_validator_indices keeps slashed validators in)."""
    return first_cut() + correlation(slashed_sum) + SLASHINGS_VECTOR * behind_per_epoch()


def eth(gwei: float) -> float:
    return gwei / GWEI
