"""Toy 2-of-3 Shamir secret sharing: the secret is where a line crosses x = 0, a share is one point on it.

The numbers are tiny on purpose, so the line can be drawn. Real schemes use a large prime field and a random slope.
"""
P = 101          # a small prime field
SECRET = 30      # the toy secret
SLOPE = 12       # the line's tilt, chosen so the drawn line does not wrap for x in 0..3
NAMES = {1: "Alice", 2: "Bob", 3: "Carol"}
FAN = (10, 30, 50, 70, 90)  # candidate secrets drawn through one stolen point


def share(x, secret=SECRET, slope=SLOPE, p=P):
    return (secret + slope * x) % p


SHARES = {x: share(x) for x in NAMES}


def lagrange_at_zero(i, xs, p):
    """The weight of the point at x = i when the line through the points at xs is read at x = 0."""
    num = den = 1
    for j in xs:
        if j != i:
            num = num * j % p
            den = den * (j - i) % p
    return num * pow(den, -1, p) % p


def rebuild(points, p=P):
    """The value at x = 0 of the line through points {x: y}."""
    return sum(y * lagrange_at_zero(x, points, p) for x, y in points.items()) % p
