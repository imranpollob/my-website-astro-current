"""Leveled against tiered on the same random updates: bytes written, files checked, space on disk."""
import random

from _compact import Leveled, Tiered

KEYS, UPDATES = 200_000, 1_000_000


def measure(tree):
    """Load every key once, then update at random. The figures are for the updates only."""
    rng = random.Random(7)
    truth, checks, peak = {}, [], 0

    def write(k, v):
        nonlocal peak
        tree.put(k, v)
        truth[k] = v
        if isinstance(tree, Leveled) and not tree.mem:
            peak = max(peak, tree.compact())

    keys = list(range(KEYS))
    rng.shuffle(keys)
    for k in keys:
        write(k, 0)
    app0, written0, peak = tree.app, tree.written(), 0
    if isinstance(tree, Tiered):
        tree.peak = 0
    for i in range(1, UPDATES + 1):
        write(rng.randrange(KEYS), i)
        if i % 5000 == 0:
            for _ in range(50):
                k = rng.randrange(KEYS)
                value, checked = tree.get(k)
                assert value == truth[k], "a read returned an old value"
                checks.append(checked)
    peak = tree.peak if isinstance(tree, Tiered) else peak
    # The newest value of every key, read straight from the tree.
    for k in rng.sample(range(KEYS), 5000):
        assert tree.get(k)[0] == truth[k]
    return dict(wa=(tree.written() - written0) / (tree.app - app0), checks=sum(checks) / len(checks),
                space=tree.disk_entries() / KEYS, peak=peak / KEYS)


def no_merging():
    """The same writes with no merge at all. Returns files checked per read at the end."""
    tree = Tiered(width=10**9)
    rng = random.Random(7)
    truth = {}
    keys = list(range(KEYS))
    rng.shuffle(keys)
    for i, k in enumerate(keys + [rng.randrange(KEYS) for _ in range(UPDATES)]):
        tree.put(k, i)
        truth[k] = i
    total = 0
    for _ in range(2000):
        k = rng.randrange(KEYS)
        value, checked = tree.get(k)
        assert value == truth[k]
        total += checked
    return dict(checks=total / 2000, files=tree.runs(), space=tree.disk_entries() / KEYS)


def results():
    lev = Leveled()
    out = dict(leveled=measure(lev), tiered=measure(Tiered()), none=no_merging())
    # Entries written for each entry moved down a level.
    out["rewrite"] = {n: written / moved for n, (moved, written) in sorted(lev.moves.items())}
    out["sizes"] = [lev.size(n) for n in range(len(lev.levels)) if lev.size(n)]
    out["targets"] = [lev.target(n) for n in range(len(out["sizes"]))]
    return out


if __name__ == "__main__":
    r = results()
    for name in ("leveled", "tiered"):
        m = r[name]
        print(name, f"write amplification {m['wa']:.1f}", f"files checked {m['checks']:.1f}",
              f"space {m['space']:.2f}", f"peak space {m['peak']:.2f}")
    print("no merging", f"files {r['none']['files']}", f"files checked {r['none']['checks']:.0f}",
          f"space {r['none']['space']:.1f}")
    print("levels", r["sizes"], "targets", r["targets"])
    print("written per entry moved down", " ".join(f"L{n}-L{n + 1} {v:.1f}" for n, v in r["rewrite"].items()))
    lev, tier, none = r["leveled"], r["tiered"], r["none"]
    # What the cards say.
    assert 14.25 < lev["wa"] < 14.75 and 5.75 < tier["wa"] < 6.25
    assert lev["checks"] < tier["checks"] and round(lev["checks"]) == 4 and round(tier["checks"]) == 7
    # No cleanup counts the first load too: "two thousand four hundred", "almost four hundred", "six times".
    assert 2350 < none["files"] < 2450 and 370 < none["checks"] < 400 and 5.9 < none["space"] < 6.1
    assert 1.0 < lev["space"] < 1.2 and tier["space"] > 2.5 and 3.6 < tier["peak"] < 4.0
    assert 1.05 < lev["peak"] < 1.3
    assert all(5 <= round(v) <= 6 for v in r["rewrite"].values())  # "five to six writes"
    assert r["targets"] == [2000, 20000, 200000]
