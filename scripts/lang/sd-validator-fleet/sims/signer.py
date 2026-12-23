"""What one signing record refuses, the walk, and the two ways to lose the record. Uses _record.py."""
from _record import Record, Vote, slashable

r = Record()
assert r.sign_block(900, "block-A") is True and r.sign_block(900, "block-A") is True
assert r.sign_block(900, "block-B") == "two blocks, one slot"
first = Vote(5, 6, "Y")
assert r.sign_vote(first) is True and r.sign_vote(first) is True
assert r.sign_vote(Vote(5, 6, "X")) == "two votes, one epoch"
assert r.sign_vote(Vote(4, 7, "Z")) == "surround" and slashable(Vote(4, 7, "Z"), first)
assert r.sign_vote(Vote(6, 7, "Z")) is True                   # the next vote in line is fine
wide = Record([Vote(4, 7, "Z")])
assert wide.sign_vote(Vote(5, 6, "Y")) == "surround"         # inside an old one is refused too
SLOT = 900
assert list(r.blocks) == [SLOT]
print(f"block slot {SLOT}: A signed, B refused")
second, wrap, after = Vote(5, 6, "X"), Vote(4, 7, "Z"), r.votes[-1]
print(f"vote {first.source} to {first.target} head {first.head}: signed; same again: signed; head {second.head}: refused; "
      f"vote {wrap.source} to {wrap.target}: refused; vote {after.source} to {after.target}: signed")

# the walk: machine 1 freezes, the standby takes over, machine 1 wakes up with an older view
walk = Record()
for epoch in (99, 100):
    assert walk.sign_vote(Vote(epoch - 1, epoch, "view-1")) is True
b = walk.sign_vote(Vote(103, 104, "Y"))
a = walk.sign_vote(Vote(100, 104, "X"))
assert b is True and a == "two votes, one epoch"
done = [v.target for v in walk.votes[:-1]]
took = walk.votes[-1]
listened = range(done[-1] + 1, took.target)
assert len(listened) == 3
print(f"walk: machine 1 signed epochs {done[0]} and {done[1]}, then stops; standby listens {', '.join(map(str, listened))}; "
      f"standby signs epoch {took.target} head {took.head}; machine 1 asks epoch {took.target} head X: refused")

# trap 1: two signers, each with its own record
one, two = Record(), Record()
x, y = Vote(9, 10, "Y"), Vote(9, 10, "X")
assert one.sign_vote(x) is True and two.sign_vote(y) is True and slashable(x, y)
print(f"two records: epoch {x.target} heads {x.head} and {y.head} both sign, slashable yes")

# trap 2: the record restored from an old backup
live = Record()
assert live.sign_vote(Vote(19, 20, "Y")) is True
backup = Record(live.votes)
assert live.sign_vote(Vote(20, 21, "Y")) is True
late = Vote(20, 21, "X")
assert live.sign_vote(late) != True and backup.sign_vote(late) is True
assert slashable(Vote(20, 21, "Y"), late)
print("old backup: signs epoch 21 a second time, slashable yes")
floored = Record(backup.votes, low=23)
assert floored.sign_vote(late) == "outside the line" and floored.sign_vote(Vote(22, 23, "Y")) is True
print("old backup with a floor in the future: refused until then")

# moving keys: history goes along, and both sides get the same line in time
LINE = 50
old = Record(high=LINE)
assert old.sign_vote(Vote(48, 49, "Y")) is True
new = Record(old.votes, low=LINE)
assert old.sign_vote(Vote(49, 50, "Y")) == "outside the line"
assert new.sign_vote(Vote(48, 49, "X")) == "outside the line" and new.sign_vote(Vote(49, 50, "Y")) is True
empty = Record()
assert empty.sign_vote(Vote(48, 49, "X")) is True              # moved without history: signs it again
print(f"handover at epoch {LINE}: old signs below it, new from it on; no history moved: slashable yes")
