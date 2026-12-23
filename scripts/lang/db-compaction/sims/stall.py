"""Catching up against following the tip, and what happens when the stall limit is lifted."""
from _stall import STOP, files_per_read, pauses, run

TICKS, TIP, SYNC = 600, 100, 1000
NO_LIMIT = 10**9


def one(rate, stop=STOP):
    tree, history, app, written = run(rate, TICKS, stop)
    p = pauses(history)
    return dict(taken=app, offered=rate * TICKS, wa=written / app, history=history,
                stalled=sum(1 for h in history if h["taken"] == 0), pauses=len(p), longest=max(p, default=0),
                merging=sum(h["merging"] for h in history) / TICKS, l0_end=history[-1]["l0"],
                l0_max=max(h["l0"] for h in history), reads=files_per_read(tree))


def results():
    return dict(tip=one(TIP), sync=one(SYNC), nolimit=one(SYNC, NO_LIMIT))


if __name__ == "__main__":
    r = results()
    for name, m in r.items():
        print(name, f"took {m['taken']} of {m['offered']}", f"stalled ticks {m['stalled']}", f"pauses {m['pauses']}",
              f"longest {m['longest']}", f"merging {m['merging']:.0%}", f"level0 end {m['l0_end']} max {m['l0_max']}",
              f"files checked {m['reads']:.1f}", f"written per entry {m['wa']:.1f}")
    tip, sync, nolimit = r["tip"], r["sync"], r["nolimit"]
    # What the cards say.
    assert tip["stalled"] == 0 and tip["taken"] == tip["offered"] and 0.22 < tip["merging"] < 0.30
    assert sync["merging"] > 0.99 and sync["stalled"] > 0.4 * TICKS and sync["longest"] >= 5
    assert sync["l0_max"] == STOP and 0.48 < sync["taken"] / sync["offered"] < 0.52
    assert nolimit["stalled"] == 0 and nolimit["taken"] == nolimit["offered"]
    # "about a hundred and fifty" files, "over a hundred and twenty" checks "instead of five".
    assert 140 < nolimit["l0_end"] < 160 and 120 < nolimit["reads"] < 130 and round(sync["reads"]) == 5
