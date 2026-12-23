"""Toy startup cost: replay every block, or load a snapshot and replay the blocks since."""
CHAIN = 50_000_000      # blocks so far
REPLAY = 50             # blocks replayed a second
NEW = 1                 # new blocks arriving a second while we catch up
SNAP_GB, LOAD_MB_S = 20, 200
SNAP_AGE = 3_600        # blocks between the snapshot and the head


def catch_up(backlog):
    """Seconds until a node that replays REPLAY a second has no backlog left."""
    return backlog / (REPLAY - NEW)


full = catch_up(CHAIN)
load = SNAP_GB * 1000 / LOAD_MB_S
since = catch_up(SNAP_AGE + load * NEW)
total = load + since
assert round(full / 86400) == 12
assert load == 100 and 2.8 < total / 60 < 3.0
print("full_replay_days", round(full / 86400))
print("load_seconds", round(load))
print("replay_since_seconds", round(since))
print("snapshot_total_minutes", round(total / 60))
