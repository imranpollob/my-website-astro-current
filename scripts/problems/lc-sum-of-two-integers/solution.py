"""Sum of Two Integers: add a and b without the operators + and -.

Rung 1: add_columns, school addition on 32 columns of bits.
Rung 2: add_loop, XOR for the digits, AND and a shift for the carries, until no carry is left.
        It only works for non-negative numbers: a negative number has endless ones in front.
Rung 3: get_sum, the same loop on 32 bit numbers, with the sign put back at the end.
The code outside the three solution functions is for the tests and the figures, and may use + and -.
"""

MASK = 0xFFFFFFFF  # 32 ones
MAX = 0x7FFFFFFF  # biggest positive


def add_columns(a, b):
    result = 0
    carry = 0
    for i in range(32):
        x = (a >> i) & 1
        y = (b >> i) & 1
        digit = x ^ y ^ carry
        carry = (x & y) | (carry & (x ^ y))
        result |= digit << i
    return result if result <= MAX else ~(result ^ MASK)


def add_loop(a, b):
    while b:
        a, b = a ^ b, (a & b) << 1
    return a


def get_sum(a, b):
    a, b = a & MASK, b & MASK
    while b:
        carry = ((a & b) << 1) & MASK
        a = (a ^ b) & MASK
        b = carry
    return a if a <= MAX else ~(a ^ MASK)


# ---------- helpers for the tests and the figures (these may use + and -) ----------
def loop_trace(a, b, bits=None, limit=64):
    """The (a, b) pair at the start of every round, ending with the pair whose b is zero.

    bits=None is rung 2 on plain Python integers, cut off after `limit` rounds.
    bits=n is rung 3 with n bit numbers (n is 32 in get_sum).
    """
    mask = (1 << bits) - 1 if bits else None
    if mask is not None:
        a, b = a & mask, b & mask
    pairs = [(a, b)]
    while b and len(pairs) <= limit:
        carry = (a & b) << 1
        a = a ^ b
        if mask is not None:
            carry, a = carry & mask, a & mask
        a, b = a, carry
        pairs.append((a, b))
    return pairs


def to_signed(value, bits):
    """Read a bits-wide pattern as a signed number (the same rule get_sum uses at its end)."""
    mask = (1 << bits) - 1
    return value if value <= mask >> 1 else ~(value ^ mask)


def column_trace(a, b, bits):
    """For each column from the right: (a bit, b bit, carry in, digit, carry out)."""
    rows = []
    carry = 0
    for i in range(bits):
        x, y = (a >> i) & 1, (b >> i) & 1
        digit = x ^ y ^ carry
        out = (x & y) | (carry & (x ^ y))
        rows.append((x, y, carry, digit, out))
        carry = out
    return rows


def rounds(a, b):
    """How many rounds get_sum runs."""
    return len(loop_trace(a, b, 32)) - 1
