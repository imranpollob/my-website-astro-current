"""LeetCode 50, Pow(x, n): every rung as its own function, plus the traces the walks show."""


def pow_by_multiplying(x, n):
    if n < 0:
        x, n = 1 / x, -n
    result = 1.0
    for _ in range(n):
        result *= x
    return result


def pow_by_halving(x, n):
    if n < 0:
        x, n = 1 / x, -n

    def power(m):
        if m == 0:
            return 1.0
        half = power(m // 2)
        if m % 2 == 0:
            return half * half
        return half * half * x

    return power(n)


def pow_by_loop(x, n):
    if n < 0:
        x, n = 1 / x, -n
    result = 1.0
    base = x
    while n > 0:
        if n % 2 == 1:
            result *= base
        base *= base
        n //= 2
    return result


def pow_half_twice(x, n):
    """The Watch out card: right answer, but the half power is worked out twice."""
    if n < 0:
        x, n = 1 / x, -n

    def power(m):
        if m == 0:
            return 1.0
        if m % 2 == 0:
            return power(m // 2) * power(m // 2)
        return power(m // 2) * power(m // 2) * x

    return power(n)


# ---------- traces shown by the walks ----------
def halving_trace(x: float, n: int) -> list[tuple[int, float]]:
    """(exponent, value) for each call of pow_by_halving, top call first (n >= 0)."""
    exps = [n]
    while exps[-1] > 0:
        exps.append(exps[-1] // 2)
    out, value = [], 1.0
    for m in reversed(exps):
        if m > 0:
            value = value * value if m % 2 == 0 else value * value * x
        out.append((m, value))
    return out[::-1]


def loop_trace(x: float, n: int) -> list[tuple[int, bool, float, float]]:
    """(n before the step, took the base, result after, base after) for pow_by_loop (n >= 0)."""
    rows, result, base = [], 1.0, x
    while n > 0:
        odd = n % 2 == 1
        if odd:
            result *= base
        base *= base
        rows.append((n, odd, result, base))
        n //= 2
    return rows
