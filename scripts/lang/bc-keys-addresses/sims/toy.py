"""The toy curve y^2 = x^3 + 7 mod 43 used in the pictures. Far too small to be safe."""
from _ec import TOY_G, TOY_N, TOY_P, add, mul

KEY = 13


def points():
    return [(x, y) for x in range(TOY_P) for y in range(TOY_P) if (y * y - x**3 - 7) % TOY_P == 0]


def hops(n):
    out = [TOY_G]
    while len(out) < n:
        out.append(add(out[-1], TOY_G, TOY_P))
    return out


if __name__ == "__main__":
    pts = points()
    assert len(pts) + 1 == TOY_N == 31 and TOY_G in pts
    path = hops(KEY)
    assert len(set(path)) == KEY and all(p in pts for p in path)
    assert add(hops(TOY_N - 1)[-1], TOY_G, TOY_P) is None
    # The shortcut: 13 = 8 + 4 + 1 takes 3 doublings and 2 additions, not 12 hops.
    end, doublings, additions = mul(KEY, TOY_G, TOY_P)
    assert end == path[-1] and (doublings, additions) == (3, 2)
    # Going back on the toy: try 1, 2, 3, ... until the landing point shows up.
    tries = next(i for i, p in enumerate(path, 1) if p == end)
    assert tries == KEY
    print("points", len(pts), "order", TOY_N, "G", TOY_G)
    print("hops", " ".join(f"{x},{y}" for x, y in path))
    print("public", end, "doublings", doublings, "additions", additions, "tries back", tries)
