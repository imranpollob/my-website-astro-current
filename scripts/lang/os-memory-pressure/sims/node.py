"""A Go node in an 8 GB container: no limit, a soft limit, a smaller cache, and the trap."""
from _mem import GC_CPU_CAP, LIMIT_GB, NODE_HOST_GB, node_at, run_node

SOFT = 7.2
assert NODE_HOST_GB - LIMIT_GB == 56.0            # the machine has room to spare when the limit kills
runs = {
    "no_soft_cache4": run_node(4.0),
    "soft_cache4": run_node(4.0, SOFT),
    "no_soft_cache2_5": run_node(2.5),
    "soft_cache6": run_node(6.0, SOFT),
}
for name, h in runs.items():
    for s, live, heap, total, share, killed in h:
        print(f"{name} step {s} live {live} heap {heap} total {total} gc {share} killed {int(killed)}")


def end(name):
    return runs[name][-1]


# No soft limit: killed with 4 GB live, although the live data alone fits the limit.
s, live, heap, total, share, killed = end("no_soft_cache4")
assert killed and live == 4.0 and heap == 8.0 and total == 8.4 and live + 0.4 < LIMIT_GB

# A soft limit 10% under the hard one: survives, and collects more often near the line.
s, live, heap, total, share, killed = end("soft_cache4")
assert not killed and live == 5.0 and heap == SOFT and total == 7.6 and SOFT == LIMIT_GB * 0.9
often = (2 * live - live) / (heap - live)       # collections per byte allocated, against no limit
print(f"collects_times_as_often {often:.2f}")
assert 2 < often < 2.5

# A smaller cache: live data stops at 3.5 GB and the doubled heap fits.
s, live, heap, total, share, killed = end("no_soft_cache2_5")
assert not killed and live == 3.5 and heap == 7.0 and total == 7.4

# The trap: a soft limit cannot shrink live data. The collector hits its cap, then memory passes.
assert any(h[4] == GC_CPU_CAP and not h[5] and h[2] == SOFT for h in runs["soft_cache6"])
s, live, heap, total, share, killed = end("soft_cache6")
assert killed and share == GC_CPU_CAP and heap > SOFT and live == 6.5
assert node_at(16, 6.0)[0] == 7.0        # "live data heads for seven"

# The restart loop: same settings, same climb, same place to die.
deaths = [run_node(4.0)[-1][:2] for _ in range(3)]
print("restart_deaths " + " ".join(f"{s}:{live}" for s, live in deaths))
assert len(set(deaths)) == 1
