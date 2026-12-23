"""A two block reorg under an indexer that saved its offset."""
from _log import MAIN, FORK, replay, apply, hashes, show

old = MAIN
new = MAIN[:4] + FORK
old_h, new_h = hashes(old), hashes(new)

# The indexer has processed blocks 0 to 5 and saved each block's hash.
table, saved = replay(old), list(old_h)
offset = len(old) - 1
assert offset == 5
print("before", "offset", offset, show(table))

# Same heights, different blocks.
assert old_h[:4] == new_h[:4]
assert old_h[4] != new_h[4] and old_h[5] != new_h[5]
print("hashes old", *old_h)
print("hashes new", *new_h)

# Bookmark by number only: carry on from block six.
naive = dict(table)
for pay in new[offset + 1 :]:
    apply(naive, pay)
print("number only", show(naive))

# Bookmark with hashes: step back to the last block both chains share, undo, apply.
undone = []
while saved[offset] != new_h[offset]:
    apply(table, old[offset], -1)
    undone.append(offset)
    saved.pop()
    offset -= 1
applied = []
for height in range(offset + 1, len(new)):
    apply(table, new[height])
    saved.append(new_h[height])
    applied.append(height)
    offset = height
print("common block", undone[-1] - 1, "undone", *undone, "applied", *applied)
assert undone == [5, 4] and applied == [4, 5, 6]
assert table == replay(new) and saved == new_h
assert naive != replay(new)
print("after", show(table))
