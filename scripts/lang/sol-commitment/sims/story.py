"""The twelve slots every card shows: 100 to 111, three of them empty, two deposits."""
from _chain import NOT_AVAILABLE, SKIPPED, Exchange, Slot, chain, get_block

ALICE = ("Alice", 50)     # USDC, in the block at slot 103, which is never certified
BOB = ("Bob", 20)         # USDC, in the block at slot 105, which is finalized

SLOTS = [
    Slot(100), Slot(101), Slot(102),
    Slot(103, certified=False, deposits=(ALICE,)),   # block made, not certified: skipped
    Slot(104), Slot(105, deposits=(BOB,)),
    Slot(106, made=False),                           # leader offline
    Slot(107), Slot(108), Slot(109),
    Slot(110, made=False),
    Slot(111),
]
FIRST_HEIGHT = 90
BLOCKS = chain(SLOTS, FIRST_HEIGHT, 99)
SKIPPED_SLOTS = [s.number for s in SLOTS if not s.final]


def run(credit_at):
    ex = Exchange(credit_at)
    for s in SLOTS:
        if s.made:                                   # the node processes it
            for user, amount in s.deposits:
                ex.processed((s.number, user), user, amount)
        for user, amount in s.deposits:              # then the network decides
            (ex.finalized if s.final else ex.skipped)((s.number, user), user, amount)
    return ex


def watch(newest_seen, treat_missing_as_skipped):
    """Walk slots 100 to 111 while the finalized tip advances; return the deposits found."""
    found, slot = [], 100
    for tip in newest_seen:
        while slot <= 111:
            got = get_block(BLOCKS, tip, slot)
            if got == NOT_AVAILABLE and not treat_missing_as_skipped:
                break                                # ask again when the tip has moved
            if got not in (NOT_AVAILABLE, SKIPPED):
                found += got.deposits
            slot += 1
    return found


good = run("finalized")
bad = run("processed")
assert len(SLOTS) == 12 and len(BLOCKS) == 9 and SKIPPED_SLOTS == [103, 106, 110]
assert [b.height for b in BLOCKS.values()] == list(range(90, 99))
assert BLOCKS[104].parent_slot == 102            # proves 103 is empty in this chain
assert BLOCKS[105].parent_slot == 104
assert good.reversals == [] and good.balance == {"Bob": 20}
assert good.rows == {(103, "Alice"): "dropped", (105, "Bob"): "credited"}
assert bad.reversals == [((103, "Alice"), "Alice", 50)] and bad.balance == {"Alice": 50, "Bob": 20}

# A finalized getBlock while the newest finalized slot is 104: 105 is not there yet, 103 is skipped.
assert get_block(BLOCKS, 104, 105) == NOT_AVAILABLE and get_block(BLOCKS, 104, 103) == SKIPPED
TIPS = [104, 111]
assert watch(TIPS, False) == [BOB]
assert watch(TIPS, True) == []                       # marked 105 empty, so Bob's deposit is lost

print("slots 100 to 111: blocks", len(BLOCKS), "empty", " ".join(map(str, SKIPPED_SLOTS)))
print("heights", BLOCKS[100].height, "to", BLOCKS[111].height)
print("credit at processed: Alice balance", bad.balance["Alice"], "reversed", len(bad.reversals))
print("credit at finalized: Alice balance", good.balance.get("Alice", 0), "reversed", len(good.reversals))
print("block 104 parent", BLOCKS[104].parent_slot)
