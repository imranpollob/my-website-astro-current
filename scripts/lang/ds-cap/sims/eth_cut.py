"""An Ethereum-like chain under a short cut: heads grow on both sides, finality stands still."""
from _chains import FINAL_BEFORE, SHARE_A, SHARE_B, SLOTS, eth_cut

r = eth_cut()
assert r["head"]["A"] > FINAL_BEFORE and r["head"]["B"] > FINAL_BEFORE     # both keep adding blocks
assert r["final"] == {"A": FINAL_BEFORE, "B": FINAL_BEFORE}                # finality frozen and equal
assert SHARE_A > SHARE_B                                                   # heavier side wins on healing
dropped = r["head"]["B"] - FINAL_BEFORE
print(f"{SLOTS} slots: A adds {r['head']['A'] - FINAL_BEFORE} blocks, B adds {r['head']['B'] - FINAL_BEFORE}")
print(f"finalized stays at {r['final']['A']} on both sides")
print(f"heal: the heavier side wins, B drops {dropped} unfinalized blocks, finalized blocks stay")
