"""An indexer stops for an hour, then catches up from its saved offset (toy rates).

The 12 second block time is Ethereum's (ethereum.org, "Blocks"), one block per slot at most.
Ten blocks a second is a made-up indexing speed.
"""
SLOT, SPEED, OUTAGE = 12, 10, 3600

behind = OUTAGE // SLOT
assert behind == 300
print("blocks behind", behind)
print("stopped for hours", OUTAGE // 3600)
print("indexing blocks a second", SPEED)

head, offset, t, step = behind, 0, 0.0, 1 / SPEED
while offset < head:
    t += step
    offset += 1  # one block indexed, saved together with its rows
    head = behind + int(t // SLOT)  # new blocks keep arriving
assert 29.5 < t < 31.5, t
print("caught up after seconds", round(t))
