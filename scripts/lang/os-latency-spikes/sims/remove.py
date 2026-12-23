"""Take one cause away, run the same blocks again, and see which one moves p99."""
import _toy as t

full = [ms for ms, _ in t.blocks()]
base99 = t.pct(full, 99)
res = {name: t.pct([ms for ms, _ in t.blocks(without=(name,))], 99) for name in t.CAUSES}

assert 300 < res["disk"] < 370 < 2400 < base99       # "a third of a second", from "two and a half"
for name, v in res.items():
    if name != "disk":
        assert v > 0.95 * base99, name
others = sum(p for name, (p, _, _) in t.CAUSES.items() if name != "disk")
assert others < 0.01 < t.CAUSES["disk"][0]           # why: the rest together are under one in a hundred

print(f"all_causes p99_ms {base99:.0f}")
for name, v in res.items():
    print(f"without {name} p99_ms {v:.0f}")
