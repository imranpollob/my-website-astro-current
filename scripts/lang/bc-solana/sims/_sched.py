"""Toy scheduler, not Agave's algorithm. Lock rule as in Agave's accounts-db/src/account_locks.rs:
readers of an account may share it; a writer excludes every other writer and reader."""

CORES = 4


def tx(name, writes=(), reads=()):
    return (name, frozenset(writes), frozenset(reads))


def conflict(a, b):
    _, aw, ar = a
    _, bw, br = b
    return bool(aw & (bw | br) or bw & (aw | ar))


def rounds(txs, cores=CORES):
    """Each transaction, in order, goes in the first round after every earlier one it collides with,
    that still has a free core."""
    out, placed = [], {}
    for i, t in enumerate(txs):
        r = 0
        for j in range(i):
            if conflict(t, txs[j]):
                r = max(r, placed[j] + 1)
        while r < len(out) and len(out[r]) >= cores:
            r += 1
        while len(out) <= r:
            out.append([])
        out[r].append(t)
        placed[i] = r
    return out


def check(txs, rs, cores=CORES):
    for r in rs:
        assert len(r) <= cores
        for i, a in enumerate(r):
            for b in r[i + 1:]:
                assert not conflict(a, b), (a[0], b[0])
    assert sorted(t[0] for r in rs for t in r) == sorted(t[0] for t in txs)


def names(rs):
    return [[t[0] for t in r] for r in rs]
