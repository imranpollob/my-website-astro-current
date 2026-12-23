"""A toy execution trace and the bisection game over it.

A trace is a list of state commitments: states[0] is the agreed start, and states[i] is the
SHA-256 hash of states[i - 1] and instruction i. A liar computes one instruction wrongly, so
that state and every later one differ.
"""
import hashlib


def sha(b):
    return hashlib.sha256(b).digest()


# official SHA-256 known answer (FIPS 180-4 example "abc")
assert sha(b"abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def step(state, i, wrong=False):
    """Run instruction i (1-based) on a state."""
    return sha(state + i.to_bytes(4, "big") + (b"!" if wrong else b""))


def trace(n, wrong_at=None):
    states = [sha(b"start")]
    for i in range(1, n + 1):
        states.append(step(states[-1], i, wrong=i == wrong_at))
    return states


def bisect(asserter, challenger):
    """Halve the disputed range until one step is left.

    Invariant: both sides agree on the state at lo and disagree on the state at hi.
    Only the midpoint commitments are compared; nothing looks up where the lie is.
    Returns (lo, hi, rounds), rounds being a list of (lo, hi, mid, agree).
    """
    assert len(asserter) == len(challenger)
    lo, hi = 0, len(asserter) - 1
    assert asserter[lo] == challenger[lo] and asserter[hi] != challenger[hi]
    rounds = []
    while hi - lo > 1:
        mid = (lo + hi) // 2
        agree = asserter[mid] == challenger[mid]
        rounds.append((lo, hi, mid, agree))
        if agree:
            lo = mid
        else:
            hi = mid
    return lo, hi, rounds


def judge(lo, hi, asserter, challenger):
    """Layer one runs one instruction from the agreed state and sees who matches."""
    assert hi == lo + 1
    truth = step(asserter[lo], hi)
    return truth, asserter[hi] == truth, challenger[hi] == truth
