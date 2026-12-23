"""Resident size is the program's own memory plus mapped file pages. Toy sizes, in GB."""
own, files = 4, 6           # anonymous memory and clean file pages that are resident
res = own + files
print("resident", res, "= own", own, "+ file pages", files)
assert res == 10


def reclaim(own, files, need):
    """The kernel can drop clean file pages and read them back later; it cannot drop these anonymous ones."""
    drop = min(files, need)
    return own, files - drop, need - drop


own2, files2, short = reclaim(own, files, 5)
print("another program needs 5: resident", own2 + files2, "= own", own2, "+ file pages", files2)
assert (own2, files2, short) == (4, 1, 0), "no kill, the program's own memory is untouched"
