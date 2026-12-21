"""Reverse Bits (LeetCode 190): every rung as its own function.

The input is a 32 bit number. The answer reads its 32 bits in the opposite order.
"""


def reverse_bits_text(n):
    """The obvious way: write 32 bits as text, flip the text, read it back."""
    return int(format(n, "032b")[::-1], 2)


def reverse_bits(n):
    """Peel the lowest bit off n, push it onto result. Exactly 32 turns."""
    result = 0
    for _ in range(32):
        result = (result << 1) | (n & 1)
        n >>= 1
    return result


# Many calls: swap halves, then halves of halves, down to neighbours.
SWAPS = [(16, 0x0000FFFF), (8, 0x00FF00FF), (4, 0x0F0F0F0F), (2, 0x33333333), (1, 0x55555555)]


def reverse_bits_halves(n):
    for k, m in SWAPS:
        n = ((n >> k) & m) | ((n & m) << k)
    return n


def reverse_bits_early_stop(n):
    """The usual bug: stop when n is empty. The zeros in front of n are never pushed."""
    result = 0
    while n:
        result = (result << 1) | (n & 1)
        n >>= 1
    return result


# ---------- helpers for the walks (any width, shown with 8 bits) ----------
def trace(n, width=8):
    """The loop turn by turn: a list of (bit, n_after, result_after)."""
    result, turns = 0, []
    for _ in range(width):
        bit = n & 1
        result = (result << 1) | bit
        n >>= 1
        turns.append((bit, n, result))
    return turns


def halves_steps(n, width=8):
    """Values before the first swap and after each swap, for a width that is a power of two."""
    assert width & (width - 1) == 0
    out = [n]
    for k, m in SWAPS:
        if k < width:
            n = ((n >> k) & m) | ((n & m) << k)
            out.append(n)
    return out
