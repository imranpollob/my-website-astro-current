"""Idle threads waiting for work fill a raw off-CPU graph; filtering to the import path fixes it."""
import _toy

PEERS = 8                      # toy: threads that wait for a message from a peer
BUSY = 0.02                    # each is busy 2 percent of the time
# The window profiled: N1 replays the toy's blocks one after another, after the upgrade.
wait_a = _toy.wait_ms(_toy.CACHE_AFTER)
seconds = _toy.BLOCKS * (_toy.cpu_ms() + wait_a) / 1000
rows = {
    "peers;waitForMessage": PEERS * seconds * (1 - BUSY),
    "importBlock;runTxs;readState;diskRead": wait_a * _toy.BLOCKS / 1000,
}
raw_total = sum(rows.values())
idle_share = rows["peers;waitForMessage"] / raw_total
print(f"peer_threads {PEERS}")
print(f"window_s {seconds:.0f} blocks_replayed {_toy.BLOCKS}")
for k in sorted(rows):
    print(f"off_cpu_seconds {k} {rows[k]:.0f}")
print(f"idle_share_raw {idle_share * 100:.0f}")
assert idle_share > 0.9
filtered = {k: v for k, v in rows.items() if k.startswith("importBlock")}
assert list(filtered) == ["importBlock;runTxs;readState;diskRead"]
print("filtered_to_import " + " ".join(filtered))
