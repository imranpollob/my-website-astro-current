"""One toy B+tree and one toy leveled LSM tree, the same hashed keys, the same blocks. Every number
the cards show is asserted and printed here."""
from _run import run

r = run()

# writes: the store is far bigger than one block's changes
assert r["accounts"] >= 100 * r["block"]
assert 6.5 < r["btree_leaf"] / r["lsm_write"] < 7.5           # "about a seventh"
assert r["btree_leaf"] < r["btree_cow"]
assert 0.8 * r["block"] < r["btree_leaf"] < 0.9 * r["block"]  # random keys: most changes hit their own page
assert r["single"] > 0.75                                    # "most for a single change"
assert (r["one_leaf"], r["one_cow"]) == (1, r["height"])

# reads: signposts, per-file indexes and filters are in memory for both
assert r["hit_plain"] > 2.5 and r["miss_plain"] > 2.5        # without filters the LSM tree reads more
assert r["hit_filter"] < 1.1 and r["miss_filter"] < 0.15     # filters close the gap for single keys
assert r["l_range"] > 2 * r["b_range"]                       # but not for ranges
assert (r["alice_files"], r["alice_plain"], r["alice_filter"]) == (4, 4, 1)

# space
assert 0.6 < r["b_full"] < 0.75                              # random inserts leave pages part empty
assert 1 < r["l_space"] < 1 / r["b_full"]                    # the leveled toy wastes less, before compression

# key order
assert r["near_leaf"] < r["btree_leaf"] / 20

print(f"accounts {r['accounts']}")
print(f"changes per block {r['block']}")
print(f"entries per page {r['page']}")
print(f"tree height {r['height']}")
print(f"leaf pages {r['leaves']}")
print(f"btree leaf pages rewritten per block {r['btree_leaf']:.0f}")
print(f"rewritten leaves holding one change percent {100 * r['single']:.0f}")
print(f"copy on write pages per block {r['btree_cow']:.0f}")
print(f"one change copies pages {r['one_cow']}")
print(f"lsm pages written per block {r['lsm_write']:.0f}")
print(f"lsm entries written per change {r['lsm_amp']:.1f}")
print("btree pages per lookup 1")
print(f"lsm pages per lookup, no filters {r['hit_plain']:.1f}")
print(f"lsm pages per lookup, with filters {r['hit_filter']:.2f}")
print(f"lsm pages for an absent key, no filters {r['miss_plain']:.1f}")
print(f"lsm pages for an absent key, with filters {r['miss_filter']:.2f}")
print(f"files that could hold Alice {r['alice_files']}")
print(f"range of 100 keys, btree pages {r['b_range']:.1f}")
print(f"range of 100 keys, lsm pages {r['l_range']:.1f}")
print(f"btree leaf pages full percent {100 * r['b_full']:.0f}")
print(f"btree disk per byte of data {1 / r['b_full']:.2f}")
print(f"lsm disk per byte of data {r['l_space']:.2f}")
print(f"neighbouring keys, leaf pages rewritten {r['near_leaf']:.0f}")
