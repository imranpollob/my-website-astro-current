"""Toy curves over tiny primes, for pictures only. Real curves use 255 or 256 bit numbers.

K: y^2 = x^3 + 7 mod 43, the shape of secp256k1 (the same toy board as the Blockchain short on keys).
R: y^2 = x^3 - 3x + b mod 43, the shape of P-256 (a = p - 3).
E: x^2 + y^2 = 1 + d x^2 y^2 mod 43 with d not a square, an Edwards curve.
"""
P = 43


def points(a, b):
    return [(x, y) for x in range(P) for y in range(P) if (y * y - x**3 - a * x - b) % P == 0]


def chord(p, q):
    """The plain line rule: slope (y2 - y1) / (x2 - x1). No special cases, so it raises when x1 equals x2."""
    s = (q[1] - p[1]) * pow(q[0] - p[0], -1, P) % P
    x = (s * s - p[0] - q[0]) % P
    return (x, (s * (p[0] - x) - p[1]) % P)


def add(p, q, a):
    """The full Weierstrass rule with all its cases. None is the zero point (at infinity)."""
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0] and (p[1] + q[1]) % P == 0:  # mirror images: nowhere
        return None
    if p == q:  # doubling: the tangent line, a different slope
        s = (3 * p[0] * p[0] + a) * pow(2 * p[1], -1, P) % P
        x = (s * s - 2 * p[0]) % P
        return (x, (s * (p[0] - x) - p[1]) % P)
    return chord(p, q)


def hops(k, g, a):
    """g, 2g, ... kg as a list."""
    out, here = [], None
    for _ in range(k):
        here = add(here, g, a)
        out.append(here)
    return out


def order(g, a):
    n, here = 1, g
    while here is not None:
        here = add(here, g, a)
        n += 1
    return n


def is_prime(n):
    return n > 1 and all(n % i for i in range(2, int(n**0.5) + 1))


K_A, K_B, K_G = 0, 7, (2, 12)

# R: the first b (from 1) whose curve has a prime number of points, at least 29, and the first point as G.
R_A = P - 3


def _find_r():
    for b in range(1, P):
        if (4 * R_A**3 + 27 * b * b) % P == 0:
            continue
        n = len(points(R_A, b)) + 1
        if is_prime(n) and n >= 29:
            return b, points(R_A, b)[2]
    raise AssertionError("no toy curve found")


R_B, R_G = _find_r()

# E: d is the first number (from 2) that is not a square mod 43.
SQUARES = {x * x % P for x in range(1, P)}
E_D = next(d for d in range(2, P) if d not in SQUARES)


def e_points():
    return [(x, y) for x in range(P) for y in range(P) if (x * x + y * y - 1 - E_D * x * x * y * y) % P == 0]


def e_add(p, q):
    """One formula for every pair. No branches."""
    t = E_D * p[0] * q[0] * p[1] * q[1] % P
    x = (p[0] * q[1] + p[1] * q[0]) * pow(1 + t, -1, P) % P
    y = (p[1] * q[1] - p[0] * q[0]) * pow(1 - t, -1, P) % P
    return (x, y)
