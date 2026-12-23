"""A small circuit breaker after Fowler's: closed, open after N failures in a row, half open after a wait."""
import _facts

CLOSED, OPEN, HALF = "closed", "open", "half_open"


class Breaker:
    def __init__(self, threshold=_facts.FOWLER_THRESHOLD, wait=10):
        self.threshold, self.wait = threshold, wait
        self.failures, self.opened_at = 0, None

    def state(self, t):
        if self.opened_at is None:
            return CLOSED
        return HALF if t - self.opened_at >= self.wait else OPEN

    def call(self, t, works):
        """Returns (was the call sent, did it succeed)."""
        if self.state(t) == OPEN:
            return False, False
        if works:
            self.failures, self.opened_at = 0, None
            return True, True
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened_at = t
        return True, False
