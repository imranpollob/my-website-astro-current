"""A toy chain read block by block, with crashes, to show where the bookmark must move."""
CHAIN = {100: [], 101: ["sigA"], 103: ["sigBob"], 104: [], 106: ["sigC"]}  # 102 and 105 were skipped


def get_blocks(start, end=106):
    """Slots that have a block, from start to end, both included."""
    return [s for s in sorted(CHAIN) if start <= s <= end]


assert get_blocks(100) == [100, 101, 103, 104, 106]
assert get_blocks(101)[0] == 101  # the bookmark's own slot comes back
print("slots_with_blocks", *get_blocks(100))


def run(mode, crash_slot):
    """Read from the bookmark, crash once while handling crash_slot, restart and finish."""
    cursor, rows, repeats, crashed = 100, {}, 0, False
    while True:
        try:
            todo = get_blocks(cursor)
            for slot in todo:
                def save():
                    nonlocal repeats
                    for sig in CHAIN[slot]:
                        key = (sig, "account")
                        repeats += key in rows
                        rows[key] = slot  # same key, same row

                boom = slot == crash_slot and not crashed
                if mode == "bookmark_first":
                    cursor = slot + 1
                    if boom:
                        crashed = True
                        raise RuntimeError
                    save()
                elif mode == "rows_then_bookmark":
                    save()
                    if boom:
                        crashed = True
                        raise RuntimeError
                    cursor = slot
                else:  # one transaction: both or neither
                    if boom:
                        crashed = True
                        raise RuntimeError
                    save()
                    cursor = slot
            return rows, repeats
        except RuntimeError:
            continue


want = {("sigA", "account"), ("sigBob", "account"), ("sigC", "account")}
for mode in ("bookmark_first", "rows_then_bookmark", "one_transaction"):
    rows, repeats = run(mode, crash_slot=103)
    lost = len(want - set(rows))
    print(mode, "lost", lost, "rows", len(rows), "repeats_ignored", repeats)
    if mode == "bookmark_first":
        assert lost == 1 and ("sigBob", "account") not in rows
    else:
        assert lost == 0 and set(rows) == want and repeats >= 1
