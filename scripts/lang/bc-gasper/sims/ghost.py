"""LMD-GHOST on a toy tree: the descent of get_head in the consensus specs (fork-choice.md).

Weight of a block = stake of the validators whose newest vote is for it or for a block built on it.
The walk starts at the justified checkpoint and takes the heaviest child until a leaf.
Simplified on purpose: equal stakes, no proposer boost (see boost.py), no branch filtering,
and no ties (asserted), so the tie-break by block root never matters.
"""

# block: parent. J is the justified checkpoint. O is older than J, and K splits off below J.
TREE = {"O": None, "J": "O", "P": "J", "Q": "P", "R": "Q", "S": "J", "X": "J", "Y": "X", "Z": "X"}

# validator: (epoch of the vote, block). Epoch 1: ten validators, one vote each.
FIRST = {"V1": (1, "R"), "V2": (1, "S"), "V3": (1, "S"), "V4": (1, "S"), "V5": (1, "S"),
         "V6": (1, "Y"), "V7": (1, "Y"), "V8": (1, "Y"), "V9": (1, "Z"), "V10": (1, "Z")}
# Epoch 2: V6 and V7 vote for S instead.
NEWER = [("V6", 2, "S"), ("V7", 2, "S")]


def update_latest(latest, votes):
    """update_latest_messages: a vote replaces the stored one only if its epoch is newer."""
    latest = dict(latest)
    for who, epoch, block in votes:
        if who not in latest or epoch > latest[who][0]:
            latest[who] = (epoch, block)
    return latest


def children(tree, block):
    return sorted(b for b, p in tree.items() if p == block)


def chain(tree, block):
    out = []
    while block is not None:
        out.append(block)
        block = tree[block]
    return out[::-1]


def weight(tree, latest, block):
    return sum(1 for _, voted in latest.values() if block in chain(tree, voted))


def get_head(tree, latest, start):
    head, path = start, [start]
    while children(tree, head):
        kids = children(tree, head)
        w = {k: weight(tree, latest, k) for k in kids}
        assert sorted(w.values()).count(max(w.values())) == 1, ("tie", w)
        head = max(kids, key=lambda k: w[k])
        path.append(head)
    return head, path


def longest_tip(tree, start):
    leaves = [b for b in tree if not children(tree, b) and start in chain(tree, b)]
    depth = {b: len(chain(tree, b)) for b in leaves}
    assert sorted(depth.values()).count(max(depth.values())) == 1
    return max(leaves, key=depth.get)


def most_voted_block(latest):
    own = {}
    for _, b in latest.values():
        own[b] = own.get(b, 0) + 1
    assert sorted(own.values()).count(max(own.values())) == 1
    return max(own, key=own.get)


def weights(latest, blocks="PQRSXYZ"):
    return {b: weight(TREE, latest, b) for b in blocks}


SECOND = update_latest(FIRST, NEWER)
HEAD1, PATH1 = get_head(TREE, FIRST, "J")
HEAD2, PATH2 = get_head(TREE, SECOND, "J")

# The puzzle: three rules, three different answers.
assert HEAD1 == "Y" and PATH1 == ["J", "X", "Y"]
assert longest_tip(TREE, "J") == "R"
assert most_voted_block(FIRST) == "S"
assert weights(FIRST) == {"P": 1, "Q": 1, "R": 1, "S": 4, "X": 5, "Y": 3, "Z": 2}
assert max(sum(1 for _, v in FIRST.values() if v == b) for b in "XYZ") == 3
# Newer votes replace older ones, and the head moves to the other branch: a reorg.
assert HEAD2 == "S" and weights(SECOND)["S"] == 6 and weights(SECOND)["X"] == 3
assert len(SECOND) == len(FIRST) == 10  # nobody counts twice
assert update_latest(SECOND, [("V6", 1, "Y")]) == SECOND  # an older vote changes nothing
assert [b for b in PATH1 if b not in PATH2] == ["X", "Y"]

# The floor: a branch that splits off below the justified checkpoint is never looked at.
LOW_TREE = {"O": None, "J": "O", "A": "J", "B": "J", "K": "O", "L": "K"}
LOW_VOTES = {f"V{i}": (1, b) for i, b in enumerate(["A"] * 3 + ["B"] + ["L"] * 6, start=1)}
LOW_HEAD, _ = get_head(LOW_TREE, LOW_VOTES, "J")
assert weight(LOW_TREE, LOW_VOTES, "K") == 6 > weight(LOW_TREE, LOW_VOTES, "J") == 4
assert get_head(LOW_TREE, LOW_VOTES, "O")[0] == "L" and LOW_HEAD == "A"

if __name__ == "__main__":
    print("weights, first votes:", weights(FIRST))
    print("longest chain tip:", longest_tip(TREE, "J"), "| most voted block:", most_voted_block(FIRST), "| GHOST head:", HEAD1, PATH1)
    print("weights, newer votes:", weights(SECOND))
    print("GHOST head:", HEAD2, PATH2)
    print("below the checkpoint: K weighs", weight(LOW_TREE, LOW_VOTES, "K"), "J weighs", weight(LOW_TREE, LOW_VOTES, "J"), "head from J:", LOW_HEAD)
