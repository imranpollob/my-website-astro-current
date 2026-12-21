"""Number of 1 Bits (LeetCode 191): every rung as its own function."""


def hamming_weight_shift(n):
    """The obvious way: look at the last bit, then drop it, until nothing is left."""
    count = 0
    while n:
        count += n & 1
        n >>= 1
    return count


def hamming_weight(n):
    """Clear the lowest one bit each turn, and count the turns."""
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count


# Many calls: build the answers for every byte once, then read a byte at a time.
BYTE_TABLE = [0] * 256
for _b in range(1, 256):
    BYTE_TABLE[_b] = BYTE_TABLE[_b >> 1] + (_b & 1)


def hamming_weight_table(n):
    count = 0
    while n:
        count += BYTE_TABLE[n & 255]
        n >>= 8
    return count


def trace_shift(n):
    """The events of hamming_weight_shift: (bit, value of n before the turn, count after)."""
    events, count = [], 0
    while n:
        bit = n & 1
        count += bit
        events.append((bit, n, count))
        n >>= 1
    return events


def trace_clear(n):
    """The events of hamming_weight: (n before, n minus one, n after, count after)."""
    events, count = [], 0
    while n:
        before, minus = n, n - 1
        n &= n - 1
        count += 1
        events.append((before, minus, n, count))
    return events
