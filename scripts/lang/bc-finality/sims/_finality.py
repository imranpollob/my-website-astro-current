"""Shared helpers: the whitepaper's catch-up odds and a port of Ethereum's epoch processing.

Constants and rules from the consensus specs (master, mainnet preset and config):
SLOT_DURATION_MS 12000, SLOTS_PER_EPOCH 32, MIN_EPOCHS_TO_INACTIVITY_PENALTY 4,
INACTIVITY_SCORE_BIAS 4, INACTIVITY_SCORE_RECOVERY_RATE 16,
INACTIVITY_PENALTY_QUOTIENT_BELLATRIX 2**24, HYSTERESIS_QUOTIENT 4, downward 1, upward 5.
"""
import math

SLOT_SECONDS = 12
SLOTS = 32
EPOCH_SECONDS = SLOT_SECONDS * SLOTS
MIN_EPOCHS_TO_LEAK = 4
SCORE_BIAS = 4
SCORE_RECOVERY = 16
QUOTIENT = 2 ** 24
GWEI = 10 ** 9


def catch_up(q, z):
    """Section 11 of the Bitcoin whitepaper: the chance an attacker with share q ever catches up
    after z blocks have been linked after the payment's block. If q >= p the chance is 1."""
    p = 1.0 - q
    if q >= p:
        return 1.0
    lam = z * (q / p)
    total = 1.0
    for k in range(z + 1):
        poisson = math.exp(-lam)
        for i in range(1, k + 1):
            poisson *= lam / i
        total -= poisson * (1 - (q / p) ** (z - k))
    return total


class Chain:
    """The finality parts of the beacon state: justification, inactivity leak, effective balances.
    Checkpoint n is the first block of epoch n. Each validator starts with 32 ETH."""

    def __init__(self, validators=100):
        self.balance = [32 * GWEI] * validators
        self.effective = [32 * GWEI] * validators
        self.score = [0] * validators
        self.epoch = 0  # the epoch now being voted on
        self.previous_justified = self.current_justified = self.finalized = 0
        self.bits = [False] * 4
        self.previous_voters = set()

    def total(self, voters=None):
        return sum(self.effective[i] for i in (range(len(self.effective)) if voters is None else voters))

    def leaking(self):
        return (self.epoch - 1) - self.finalized > MIN_EPOCHS_TO_LEAK

    def end_epoch(self, voters):
        """Process the end of the current epoch, in the spec's order."""
        voters = set(voters)
        if self.epoch > 1:
            self._justify(voters)
        if self.epoch > 0:
            leak = self.leaking()
            for i in range(len(self.score)):
                if i in self.previous_voters:
                    self.score[i] = max(0, self.score[i] - 1)
                else:
                    self.score[i] += SCORE_BIAS
                if not leak:
                    self.score[i] = max(0, self.score[i] - SCORE_RECOVERY)
            for i in range(len(self.balance)):
                if i not in self.previous_voters:
                    self.balance[i] -= self.effective[i] * self.score[i] // (SCORE_BIAS * QUOTIENT)
        for i, bal in enumerate(self.balance):
            step = GWEI // 4
            if bal + step < self.effective[i] or self.effective[i] + step * 5 < bal:
                self.effective[i] = min(bal - bal % GWEI, 32 * GWEI)
        self.previous_voters = voters
        self.epoch += 1

    def _justify(self, voters):
        """weigh_justification_and_finalization, line for line."""
        current, previous = self.epoch, self.epoch - 1
        total = self.total()
        old_previous, old_current = self.previous_justified, self.current_justified
        self.previous_justified = self.current_justified
        self.bits[1:] = self.bits[:3]
        self.bits[0] = False
        if self.total(self.previous_voters) * 3 >= total * 2:
            self.current_justified = previous
            self.bits[1] = True
        if self.total(voters) * 3 >= total * 2:
            self.current_justified = current
            self.bits[0] = True
        b = self.bits
        if all(b[1:4]) and old_previous + 3 == current:
            self.finalized = old_previous
        if all(b[1:3]) and old_previous + 2 == current:
            self.finalized = old_previous
        if all(b[0:3]) and old_current + 2 == current:
            self.finalized = old_current
        if all(b[0:2]) and old_current + 1 == current:
            self.finalized = old_current
