"""One lost packet, delivered in order. Times are toy milliseconds."""
from _tcp import RTT_MS, in_order

# Eight packets, one a millisecond; packet 3 is lost and its copy arrives one round trip later.
LOST, N = 3, 8
arr = [(n + (RTT_MS if n == LOST else 0), n) for n in range(1, N + 1)]
read = in_order(arr)
held = [n for n in range(LOST + 1, N + 1) if read[n] > n]
print(f"one stream: lost {LOST}, held {held[0]} to {held[-1]}, readable at {read[LOST]} ms")
assert held == list(range(4, 9)) and all(read[n] == read[LOST] for n in held)
assert read[1] == 1 and read[2] == 2

# Three calls, two packets each. Shared connection: balance, block, nonce take turns.
# The block call's first packet is lost.
ORDER = [("balance", 0), ("block", 0), ("nonce", 0), ("balance", 1), ("block", 1), ("nonce", 1)]
LOST_AT = ("block", 0)
times = [i + 1 + (RTT_MS if p == LOST_AT else 0) for i, p in enumerate(ORDER)]
shared = in_order([(t, i) for i, t in enumerate(times)])
done_shared = {name: max(shared[i] for i, p in enumerate(ORDER) if p[0] == name) for name, _ in ORDER}
done_apart = {}
for name, _ in ORDER:
    mine = [i for i, p in enumerate(ORDER) if p[0] == name]
    done_apart[name] = max(in_order([(times[i], k) for k, i in enumerate(mine)]).values())
late_shared = sorted(n for n, t in done_shared.items() if t > RTT_MS)
late_apart = sorted(n for n, t in done_apart.items() if t > RTT_MS)
print(f"shared connection, late: {', '.join(late_shared)}")
print(f"separate connections, late: {', '.join(late_apart)}")
assert late_shared == ["balance", "block", "nonce"] and late_apart == ["block"]
