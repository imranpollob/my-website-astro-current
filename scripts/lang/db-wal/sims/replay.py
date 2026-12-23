"""The trap: redo runs on a page that already has the change."""
OLD, DEP = 10, 5
NEW = OLD + DEP


def redo_add(page):
    page["balance"] += DEP
    return page


def redo_set(page):
    page["balance"] = NEW
    return page


def redo_numbered(page, lsn=2):
    """Each page remembers the number of the last log record applied to it (the LSN idea in ARIES)."""
    if page["lsn"] < lsn:
        page["balance"] += DEP
        page["lsn"] = lsn
    return page


done = {"balance": NEW, "lsn": 2}  # the page reached disk before the cut
assert redo_add(dict(done))["balance"] == 20
assert redo_set(dict(done))["balance"] == 15
assert redo_numbered(dict(done))["balance"] == 15
behind = {"balance": OLD, "lsn": 0}  # the page did not
assert redo_numbered(dict(behind))["balance"] == 15 and redo_set(dict(behind))["balance"] == 15
twice = redo_numbered(redo_numbered(dict(behind)))
assert twice["balance"] == 15
print("page already updated, replay add", redo_add(dict(done))["balance"])
print("page already updated, replay set", redo_set(dict(done))["balance"])
print("page already updated, replay with page number", redo_numbered(dict(done))["balance"])
print("number of the note, and on the page", done["lsn"])
