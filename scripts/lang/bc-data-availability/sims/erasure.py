"""Reed-Solomon style erasure coding over a small prime field (a toy, not Ethereum's field).

k data values fix one polynomial of degree below k. Evaluating it at 2k points doubles the data,
and any k of those points give the whole polynomial back.
"""
from itertools import combinations

P = 257  # a small prime, big enough for the toy values


def lagrange(points, x):
    """The value at x of the one polynomial through the points, modulo P."""
    total = 0
    for i, (xi, yi) in enumerate(points):
        num, den = 1, 1
        for j, (xj, _) in enumerate(points):
            if j != i:
                num = num * (x - xj) % P
                den = den * (xi - xj) % P
        total = (total + yi * num * pow(den, -1, P)) % P
    return total


def extend(data):
    k = len(data)
    known = list(enumerate(data))
    return [lagrange(known, x) for x in range(2 * k)]


def recover(k, points):
    assert len(points) >= k
    return [lagrange(points[:k], x) for x in range(2 * k)]


def main():
    # the line on the card: two numbers become four
    line = extend([3, 5])
    assert line == [3, 5, 7, 9]
    pairs = list(combinations(range(4), 2))
    for pair in pairs:
        assert recover(2, [(x, line[x]) for x in pair]) == line
    # one point alone fits many lines, so it is not enough
    slopes = {(y1 - line[0]) % P for y1 in range(P)}
    assert len(slopes) == P
    print(f"line data 3 5 extended {' '.join(map(str, line))} pairs_that_rebuild {len(pairs)} of {len(pairs)}")

    # four numbers become eight: every half rebuilds, three pieces do not
    data = [3, 8, 5, 2]
    ext = extend(data)
    assert ext[:4] == data and len(ext) == 8
    quads = list(combinations(range(8), 4))
    for q in quads:
        assert recover(4, [(x, ext[x]) for x in q]) == ext
    assert len(quads) == 70
    # three points leave the value elsewhere completely open
    three = [(x, ext[x]) for x in (0, 1, 2)]
    open_values = {lagrange(three + [(3, y)], 4) for y in range(P)}
    assert len(open_values) == P
    print(f"quad data {' '.join(map(str, data))} extended {' '.join(map(str, ext))} halves_that_rebuild {len(quads)} of {len(quads)} three_enough no")


if __name__ == "__main__":
    main()
