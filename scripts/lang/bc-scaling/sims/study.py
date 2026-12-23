"""Croman et al. 2016, "On Scaling Decentralized Blockchains": what they measured and concluded.

Quoted figures (section 3): effective throughput 496 Kbps for 50% of nodes, 55 Kbps for 90%; so at a
10 minute interval the block should not exceed 4 MB (90% of nodes) or 38 MB (50%).
"""
INTERVAL = 600
LIMIT = {90: 4, 50: 38}
RATE = {90: 55, 50: 496}          # kilobits per second
# 55 kbps for 600 s is about 4 MB; 496 kbps for 600 s is about 37 MB (the paper prints 38).
for pct in (90, 50):
    mb = RATE[pct] * 1000 * INTERVAL / 8 / 1e6
    assert abs(mb - LIMIT[pct]) < 1.0, (pct, mb)
    print(f"percent {pct} limit_mb {LIMIT[pct]} rate_kbps {RATE[pct]}")
TPS_AT_4MB = 27
print(f"tps_at_4mb {TPS_AT_4MB} interval {INTERVAL}")
