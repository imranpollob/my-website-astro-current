"""Catching up by request and response: ranges of blocks, each checked against the chain of hashes."""
import hashlib

from _facts import MAX_BLOCKS


def h(text):
    return hashlib.sha256(text.encode()).hexdigest()


def make(height, parent, body):
    return (height, parent, body, h(f"{height}|{parent}|{body}"))


chain, parent = {}, "0" * 64
for n in range(0, 1000):
    chain[n] = make(n, parent, f"payments of block {n}")
    parent = chain[n][3]


def honest(start, count):
    return [chain[n] for n in range(start, start + count)]


def mallory(start, count):
    batch = honest(start, count)
    height, parent, _, _ = batch[40]
    batch[40] = make(height, parent, "Mallory gets a thousand")   # well formed, but not the block that follows
    return batch


def fits(tip, batch, start, count):
    """Right numbers, and every block names the one before it."""
    if [b[0] for b in batch] != list(range(start, start + count)):
        return False
    for block in batch:
        if block[1] != tip or block[3] != h(f"{block[0]}|{block[1]}|{block[2]}"):
            return False
        tip = block[3]
    return True


have = 499
tip, start, peers, log = chain[have][3], have + 1, [honest, mallory, honest, honest, honest], []
turn = 0
while start <= 999:
    count = min(MAX_BLOCKS, 999 - start + 1)
    peer = peers[turn]
    turn += 1
    batch = peer(start, count)
    ok = fits(tip, batch, start, count)
    log.append((start, start + count - 1, peer.__name__, ok))
    if ok:
        tip, start = batch[-1][3], start + count
assert tip == chain[999][3]
good = [r for r in log if r[3]]
assert [r[1] - r[0] + 1 for r in good] == [128, 128, 128, 116]
assert sum(r[1] - r[0] + 1 for r in good) == 500 and len(log) == 5
assert [r for r in log if not r[3]] == [(628, 755, "mallory", False)]
print(f"missed 500 first 500 last 999 cap {MAX_BLOCKS} good_requests {len(good)}")
for first, last, who, ok in log:
    print(f"range {first} {last} {who} {'fits' if ok else 'breaks'}")
