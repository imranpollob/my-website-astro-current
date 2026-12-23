"""One real ripple from the toy tree: level 0 merges into level 1, then one file moves to level 2."""
from _stall import KEYS, loaded


def results():
    tree, rng = loaded()
    for round_ in range(1, 50):
        while True:
            tree.put(rng.randrange(KEYS), round_)
            if not tree.mem:
                break
        if tree.pick() is not None:
            break
    first = tree.pick()
    assert first.level == 0
    l1_before = tree.size(0)
    tree.finish(first)
    l1_after = tree.size(0)
    second = tree.pick()
    assert second.level == 1
    span = lambda f: (f.lo / KEYS, f.hi / KEYS)
    return dict(
        l0_files=len(first.inputs), l0_entries=sum(map(len, first.inputs)), l1_files=len(first.below),
        l1_before=l1_before, l1_after=l1_after, l1_target=tree.target(0),
        moved=sum(map(len, second.inputs)), below_files=len(second.below), below=sum(map(len, second.below)),
        written=second.cost, moved_span=span(second.inputs[0]), below_spans=[span(f) for f in second.below],
    )


if __name__ == "__main__":
    r = results()
    print("level0 files", r["l0_files"], "entries", r["l0_entries"], "level1", r["l1_before"], "->", r["l1_after"],
          "target", r["l1_target"])
    print("moved", r["moved"], "overlapping files", r["below_files"], "entries", r["below"], "written", r["written"])
    assert r["l0_files"] == 4 and r["l1_target"] == 2000 and 3900 < r["l1_after"] < 4000
    assert r["moved"] == 500 and r["below_files"] == 9 and 4900 < r["written"] < 5000
    # The nine files below really do cover the moved file's keys.
    lo, hi = r["moved_span"]
    assert all(a <= hi and lo <= b for a, b in r["below_spans"])
    assert r["below_spans"][0][0] <= lo and hi <= r["below_spans"][-1][1]
