"""What makes two signed blocks evidence, and what a slashed validator loses (Electra rules).

Signatures here are a toy (a hash of a secret and the message), not BLS.
"""
from hashlib import sha256

GWEI = 10**9
INC = GWEI                       # EFFECTIVE_BALANCE_INCREMENT
QUOTIENT = 4096                  # MIN_SLASHING_PENALTY_QUOTIENT_ELECTRA
MULT = 3                         # PROPORTIONAL_SLASHING_MULTIPLIER_BELLATRIX


def sign(secret: str, slot: int, block: str) -> str:
    return sha256(f"{secret}|{slot}|{block}".encode()).hexdigest()


def slashable(a, b, secret: str, slashed=False) -> bool:
    """The checks of process_proposer_slashing: same slot, same proposer, different blocks, both signed."""
    (who_a, slot_a, block_a, sig_a), (who_b, slot_b, block_b, sig_b) = a, b
    return (slot_a == slot_b and who_a == who_b and block_a != block_b and not slashed
            and sig_a == sign(secret, slot_a, block_a) and sig_b == sign(secret, slot_b, block_b))


def block(slot, name, who="V3", secret="k3"):
    return (who, slot, name, sign(secret, slot, name))


a, b = block(77, "pay Bob"), block(77, "pay Carol")
assert slashable(a, b, "k3")
assert not slashable(a, a, "k3")                            # the same block twice is fine
assert not slashable(a, block(78, "pay Carol"), "k3")       # different slots are fine
assert not slashable(a, ("V3", 77, "forged", "00"), "k3")   # nobody can frame V3 without the key
assert not slashable(a, b, "k3", slashed=True)              # only once
print(f"evidence slot {a[1]} blocks {a[2]!r} {b[2]!r} slashable yes")


def penalties(stake: int, total: int, slashed: int) -> tuple[int, int]:
    """(at once, halfway through the exit) in Gwei, for one slashed validator. slash_validator and process_slashings."""
    first = stake // QUOTIENT
    adjusted = min(slashed * MULT, total)
    per_increment = adjusted // (total // INC)
    return first, per_increment * (stake // INC)


STAKE = 32 * GWEI
TOTAL = 1_000_000 * STAKE                                   # a round toy network
cases = {"alone": STAKE, "1%": TOTAL // 100, "10%": TOTAL // 10, "34%": TOTAL * 34 // 100}
print(f"network validators {TOTAL // STAKE}")
for name, slashed in cases.items():
    first, later = penalties(STAKE, TOTAL, slashed)
    lost = min(first + later, STAKE)
    print(f"slashed {name} first {first / GWEI:.7f} later {later / GWEI:.6f} lost {lost / GWEI:.4f} of 32 percent {100 * lost / STAKE:.3f}")

first, later = penalties(STAKE, TOTAL, STAKE)
assert first == 7_812_500 and first + later < STAKE // 1000          # alone: under a tenth of one percent
assert penalties(STAKE, TOTAL, TOTAL // 10)[1] == STAKE * 3 // 10    # one in ten together: three tenths gone
assert penalties(STAKE, TOTAL, TOTAL * 34 // 100)[1] == STAKE        # over a third together: everything
