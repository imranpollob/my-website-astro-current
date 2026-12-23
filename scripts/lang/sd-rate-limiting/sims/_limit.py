"""Toy rate limiters. Time is in whole milliseconds, so every count is exact."""


class TokenBucket:
    """Holds up to `burst` tokens and gains `per_second` tokens each second. A request spends one."""

    def __init__(self, burst, per_second):
        assert 1000 % per_second == 0
        self.cost = 1000 // per_second  # milliseconds of drip that make one token
        self.cap = burst * self.cost
        self.credit = self.cap
        self.last = 0

    def allow(self, t):
        self.credit = min(self.cap, self.credit + (t - self.last))
        self.last = t
        if self.credit < self.cost:
            return False
        self.credit -= self.cost
        return True

    def tokens(self):
        return self.credit // self.cost

    def wait_ms(self):
        """Milliseconds until one whole token is there."""
        return max(0, self.cost - self.credit)


class FixedWindow:
    """Counts requests in each window, and starts again from zero at the next one."""

    def __init__(self, limit, window=60_000):
        self.limit, self.window = limit, window
        self.counts = {}

    def allow(self, t):
        k = t // self.window
        if self.counts.get(k, 0) >= self.limit:
            return False
        self.counts[k] = self.counts.get(k, 0) + 1
        return True


class SlidingLog:
    """Keeps the time of each request it let in, and counts those in the last window."""

    def __init__(self, limit, window=60_000):
        self.limit, self.window = limit, window
        self.times = []

    def allow(self, t):
        self.times = [x for x in self.times if x > t - self.window]
        if len(self.times) >= self.limit:
            return False
        self.times.append(t)
        return True


class SlidingCounter:
    """Two counts. The previous window is weighted by the share of it still in view."""

    def __init__(self, limit, window=60_000):
        self.limit, self.window = limit, window
        self.counts = {}

    def estimate_times_window(self, t):
        k, gone = divmod(t, self.window)
        return self.counts.get(k - 1, 0) * (self.window - gone) + self.counts.get(k, 0) * self.window

    def allow(self, t):
        if self.estimate_times_window(t) >= self.limit * self.window:
            return False
        k = t // self.window
        self.counts[k] = self.counts.get(k, 0) + 1
        return True


def most_in_any_window(times, window=60_000):
    """The most accepted requests that fall inside any one window-long stretch."""
    times = sorted(times)
    best = lo = 0
    for hi, t in enumerate(times):
        while times[lo] <= t - window:
            lo += 1
        best = max(best, hi - lo + 1)
    return best
