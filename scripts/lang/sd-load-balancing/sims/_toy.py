"""Toy queue model shared by the sims: single-server FIFO queues, Poisson arrivals.

Time is in milliseconds. Every request carries one pre-drawn exponential number, so all policies
see the very same requests (common random numbers); the service time is that number times the
server's mean service time.
"""
import bisect
import random


def make_requests(n, rate_per_ms, seed):
    rng = random.Random(seed)
    t, out = 0.0, []
    for _ in range(n):
        t += rng.expovariate(rate_per_ms)
        out.append((t, rng.expovariate(1.0)))
    return out


class Fleet:
    """Servers with FIFO queues. Each server keeps its sorted completion times."""

    def __init__(self, means):
        self.means = list(means)
        self.free = [0.0] * len(means)          # when each server finishes its last queued request
        self.done = [[] for _ in means]         # completion times, ascending

    def active(self, i, t):
        d = self.done[i]
        return len(d) - bisect.bisect_right(d, t)

    def send(self, i, t, base):
        start = max(t, self.free[i])
        end = start + base * self.means[i]
        self.free[i] = end
        self.done[i].append(end)
        return end - t


def p99(xs):
    s = sorted(xs)
    return s[int(0.99 * (len(s) - 1))]


def mean(xs):
    return sum(xs) / len(xs)
