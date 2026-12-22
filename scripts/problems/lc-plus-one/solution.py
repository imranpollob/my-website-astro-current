"""Plus One (LeetCode 66). Every rung is its own function.

The code card shows plus_one line for line.
"""


def plus_one_number(digits):
    number = 0
    for d in digits:
        number = number * 10 + d
    number += 1
    return [int(c) for c in str(number)]


def plus_one_carry(digits):
    """School addition: every digit is visited, even after the carry is gone."""
    result = []
    carry = 1
    for i in reversed(range(len(digits))):
        total = digits[i] + carry
        result.append(total % 10)
        carry = total // 10
    if carry:
        result.append(carry)
    return result[::-1]


def plus_one(digits):
    for i in reversed(range(len(digits))):
        if digits[i] < 9:
            digits[i] += 1
            return digits
        digits[i] = 0
    return [1] + digits


def trace(digits):
    """The steps the walk shows: (index, digit before, digit after, stops here)."""
    steps = []
    for i in reversed(range(len(digits))):
        if digits[i] < 9:
            steps.append((i, digits[i], digits[i] + 1, True))
            break
        steps.append((i, 9, 0, False))
    return steps


def carry_trace(digits):
    """The school addition walk: (index, digit, carry in, digit written, carry out)."""
    carry, steps = 1, []
    for i in reversed(range(len(digits))):
        total = digits[i] + carry
        steps.append((i, digits[i], carry, total % 10, total // 10))
        carry = total // 10
    return steps
