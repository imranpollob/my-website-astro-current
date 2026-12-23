"""One hundred real header filters (blocks 26695734 to 26695833), asked about made-up addresses."""
import random

from _bloom import ETH_BITS, eth_positions, padded

rows = [line.split("\t") for line in open("blooms.tsv").read().splitlines()]
assert [int(n) for n, _ in rows] == list(range(26695734, 26695834))
blooms = [int(b, 16) for _, b in rows]
lit = [bin(b).count("1") / ETH_BITS for b in blooms]
print("blocks", len(blooms), "mean_lit %.3f min %.3f max %.3f" % (sum(lit) / len(lit), min(lit), max(lit)))
print("blocks_over_half_lit", sum(x > 0.5 for x in lit), "blocks_every_bit_lit", sum(x == 1 for x in lit))

rng = random.Random(7)
PROBES, maybes = 2000, 0
masks = [sum(1 << p for p in set(eth_positions(padded(rng.randbytes(20))))) for _ in range(PROBES)]
for m in masks:
    maybes += sum(b & m == m for b in blooms)
print("made_up_addresses", PROBES, "mean_maybe_blocks_of_100 %.1f" % (maybes / PROBES))
assert 0.78 < sum(lit) / len(lit) < 0.83 and 55 < maybes / PROBES < 70

# ten bars for the picture: the first block of each run of ten
print("lit_every_tenth_block", " ".join(f"{lit[i]:.2f}" for i in range(0, 100, 10)))
