"""The drawn ring: servers and twelve keys at places we chose, in degrees clockwise from the top."""
SERVERS = {"S1": 30, "S2": 150, "S3": 330}       # one place each: the arcs come out unequal
NEW = ("S4", 210)
KEYS = [15 + 30 * i for i in range(12)]
# the same ring with four places per server, for the virtual node picture
MANY = {"S1": (10, 100, 220, 280), "S2": (40, 160, 250, 340), "S3": (70, 130, 190, 310)}
NEW_MANY = ("S4", (55, 145, 205, 325))


def owner(servers, angle):
    """The first server at or after angle, going clockwise."""
    return min(servers, key=lambda s: min((p - angle) % 360 for p in (servers[s] if isinstance(servers[s], tuple) else (servers[s],))))


def moves(servers, name, places):
    after = dict(servers, **{name: places})
    return [(k, owner(servers, k), owner(after, k)) for k in KEYS if owner(servers, k) != owner(after, k)]


if __name__ == "__main__":
    held = [sum(owner(SERVERS, k) == s for k in KEYS) for s in SERVERS]
    assert held == [2, 4, 6]                                                 # uneven arcs
    print("one point each, keys held:", held)
    one = moves(SERVERS, *NEW)
    assert [(a, b) for _, a, b in one] == [("S3", "S4"), ("S3", "S4")]       # one arc, one giver
    print("one point each: %d of %d keys move, from %s" % (len(one), len(KEYS), sorted({a for _, a, _ in one})))
    many = moves(MANY, *NEW_MANY)
    assert {b for _, _, b in many} == {"S4"}
    givers = sorted({a for _, a, _ in many})
    assert givers == ["S1", "S2", "S3"]                                      # everyone gives a little
    print("four points each: %d of %d keys move, from %s" % (len(many), len(KEYS), givers))
