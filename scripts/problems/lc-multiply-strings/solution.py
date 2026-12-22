"""LeetCode 43, Multiply Strings. Two rungs, plus the traces the walks draw.

The problem's note forbids turning a whole input into an integer, so both rungs
only ever convert one digit at a time.
"""


def times_digit(num, digit):
    """num (a digit string) times one digit 0 to 9, as a string."""
    out, carry = [], 0
    for c in reversed(num):
        carry, ones = divmod(int(c) * digit + carry, 10)
        out.append(str(ones))
    if carry:
        out.append(str(carry))
    return "".join(reversed(out)).lstrip("0") or "0"


def add_strings(x, y):
    """The sum of two digit strings, right to left with a carry."""
    out, carry = [], 0
    i, j = len(x) - 1, len(y) - 1
    while i >= 0 or j >= 0 or carry:
        a = int(x[i]) if i >= 0 else 0
        b = int(y[j]) if j >= 0 else 0
        carry, ones = divmod(a + b + carry, 10)
        out.append(str(ones))
        i, j = i - 1, j - 1
    return "".join(reversed(out)).lstrip("0") or "0"


def multiply_rows(num1, num2):
    """Rung 1, paper multiplication: one shifted row per digit of num2, added up."""
    total = "0"
    for place, d in enumerate(reversed(num2)):
        row = times_digit(num1, int(d)) + "0" * place
        total = add_strings(total, row)
    return total


def multiply(num1, num2):
    if num1 == "0" or num2 == "0":
        return "0"
    box = [0] * (len(num1) + len(num2))
    for i, c in enumerate(num1):
        for j, d in enumerate(num2):
            box[i + j + 1] += int(c) * int(d)
    for k in range(len(box) - 1, 0, -1):
        box[k - 1] += box[k] // 10
        box[k] %= 10
    return "".join(map(str, box)).lstrip("0")


# ---------- traces for the walks ----------
def trace_rows(num1, num2):
    """(digit of num2, its place from the right, the shifted row, the total after adding it)."""
    total, out = "0", []
    for place, d in enumerate(reversed(num2)):
        row = times_digit(num1, int(d)) + "0" * place
        total = add_strings(total, row)
        out.append((int(d), place, row, total))
    return out


def trace_add(x, y):
    """(digit of x, digit of y, carry in, digit written, carry out) for each column, right to left."""
    out, carry = [], 0
    width = max(len(x), len(y))
    for a, b in zip(x.zfill(width)[::-1], y.zfill(width)[::-1]):
        total = int(a) + int(b) + carry
        out.append((int(a), int(b), carry, total % 10, total // 10))
        carry = total // 10
    return out


def trace_drop(num1, num2):
    """(i, j, box index, product, value before, value after) for each pair, in code order."""
    box = [0] * (len(num1) + len(num2))
    out = []
    for i, c in enumerate(num1):
        for j, d in enumerate(num2):
            k, p = i + j + 1, int(c) * int(d)
            before = box[k]
            box[k] += p
            out.append((i, j, k, p, before, box[k]))
    return out


def trace_carry(num1, num2):
    """(box index, value found there, digit kept, carry sent left) for the sweep, then the boxes."""
    box = [0] * (len(num1) + len(num2))
    for _, _, k, p, _, _ in trace_drop(num1, num2):
        box[k] += p
    out = []
    for k in range(len(box) - 1, 0, -1):
        value = box[k]
        box[k - 1] += value // 10
        box[k] %= 10
        out.append((k, value, box[k], value // 10))
    return out, box


def count_steps(num1, num2):
    """Single digit steps of each rung, and the temporary digit strings rung 1 builds."""
    rows_steps, strings, total = 0, 0, "0"
    for place, d in enumerate(reversed(num2)):
        rows_steps += len(num1)                     # one digit product per digit of num1
        row = times_digit(num1, int(d)) + "0" * place
        new = add_strings(total, row)
        rows_steps += max(len(new), len(total), len(row))  # one column per step of the addition
        total = new
        strings += 2                                # the row and the new total
    m, n = len(num1), len(num2)
    return rows_steps, m * n + (m + n - 1), strings
