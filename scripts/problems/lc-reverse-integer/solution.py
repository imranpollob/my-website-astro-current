"""Reverse Integer (LeetCode 7): every rung as its own function.

Reverse the digits of a signed 32 bit integer and keep the sign. If the reversed value is
outside the signed 32 bit range, the answer is 0. The task says to assume 64 bit integers
cannot be stored, so the last rung never holds a value outside the range.
"""

LIMIT = 2147483647


def reverse_integer_text(x):
    """The obvious way: flip the digits as text, then check the range at the end."""
    flipped = int(str(abs(x))[::-1])
    if x < 0:
        flipped = -flipped
    if flipped < -LIMIT - 1 or flipped > LIMIT:
        return 0
    return flipped


def reverse_integer(x):
    """Move one digit at a time, and ask whether the push fits before making it."""
    if x == -LIMIT - 1:
        return 0
    sign = -1 if x < 0 else 1
    x = abs(x)
    result = 0
    while x > 0:
        digit = x % 10
        x //= 10
        if result > (LIMIT - digit) // 10:
            return 0
        result = result * 10 + digit
    return sign * result


def reverse_integer_late_check(x, wrap=lambda v: v):
    """The usual bug: push first, compare afterwards. wrap imitates a fixed width integer."""
    sign = -1 if x < 0 else 1
    x = abs(x)
    result = 0
    while x > 0:
        result = wrap(result * 10 + x % 10)
        x //= 10
        if result > LIMIT:
            return 0
    return sign * result


def wrap32(v):
    """Keep the low 32 bits, read as a signed number, as Java int arithmetic does."""
    return (v + LIMIT + 1) % (2 * LIMIT + 2) - (LIMIT + 1)


# ---------- helpers for the walks ----------
def trace(x):
    """The loop turn by turn for x, ignoring its sign.

    Each turn is (digit, x_after, result_before, bound, fits, result_after).
    """
    x = abs(x)
    result, turns = 0, []
    while x > 0:
        digit = x % 10
        x //= 10
        bound = (LIMIT - digit) // 10
        fits = result <= bound
        after = result * 10 + digit if fits else result
        turns.append((digit, x, result, bound, fits, after))
        result = after
        if not fits:
            break
    return turns
