"""Every order of two 4 ether withdrawals against a balance of 5, under each rule in the toy database."""
from _db import AMOUNT, START, all_orders, balance, paid_out, play

LEVELS = ("read committed", "snapshot", "serializable")


def summary(cfg):
    ends = all_orders(cfg)
    over = [s for s in ends if paid_out(s) > START]
    stored = sorted({balance(s, cfg["storage"]) for s in over})
    aborts = sum(any(t["aborts"] for t in s["tx"].values()) for s in ends)
    return len(ends), len(over), stored, aborts


RESULT = {}
# The row lock is run at read committed only: the toy does not model when a lock waiter's snapshot is taken.
for name, extra, levels in (("plain", {}, LEVELS), ("row lock", {"lock": True}, LEVELS[:1]),
                            ("rule", {"check": True}, LEVELS[:1]), ("retry write only", {"retry": "write"}, LEVELS[2:])):
    for level in levels:
        for storage in ("row-abs", "row-sub", "entries"):
            cfg = {"level": level, "storage": storage, **extra}
            RESULT[name, level, storage] = summary(cfg)
            n, over, stored, aborts = RESULT[name, level, storage]
            print(f"{name:16} {level:15} {storage:8} orders={n:3} overdraw={over:3} stored={stored} orders_with_abort={aborts}")


def over(name, level, storage):
    return RESULT[name, level, storage][1]


# read committed loses an update on a balance row, and lets every storage style overdraw
assert over("plain", "read committed", "row-abs") > 0 and RESULT["plain", "read committed", "row-abs"][2] == [1]
assert over("plain", "read committed", "row-sub") > 0 and RESULT["plain", "read committed", "row-sub"][2] == [-3]
assert over("plain", "read committed", "entries") > 0 and RESULT["plain", "read committed", "entries"][2] == [-3]
# snapshot stops it on the row, but not on entries (write skew)
assert over("plain", "snapshot", "row-abs") == 0 and over("plain", "snapshot", "row-sub") == 0
assert over("plain", "snapshot", "entries") > 0 and RESULT["plain", "snapshot", "entries"][2] == [-3]
# serializable stops all three, by aborting one in some orders
for storage in ("row-abs", "row-sub", "entries"):
    assert over("plain", "serializable", storage) == 0 and RESULT["plain", "serializable", storage][3] > 0
    assert over("row lock", "read committed", storage) == 0
# a rule on the row refuses a negative value, but not a lost update that stores 1
assert over("rule", "read committed", "row-sub") == 0
assert over("rule", "read committed", "row-abs") > 0
# redoing only the write after an abort brings the bug back
assert over("retry write only", "serializable", "row-abs") > 0
assert over("retry write only", "serializable", "entries") > 0


# the counts card 12 says out loud
for (name, level, storage), counts in {
        ("plain", "read committed", "row-abs"): (8, 6), ("plain", "read committed", "entries"): (20, 18),
        ("plain", "snapshot", "row-abs"): (8, 0), ("plain", "snapshot", "entries"): (20, 18),
        ("plain", "serializable", "row-abs"): (8, 0), ("plain", "serializable", "entries"): (20, 0),
        ("row lock", "read committed", "row-abs"): (2, 0), ("row lock", "read committed", "entries"): (2, 0)}.items():
    assert RESULT[name, level, storage][:2] == counts, (name, level, storage, RESULT[name, level, storage])


def show(title, cfg, order):
    s = play(cfg, order)
    print(f"\n{title}: paid out {paid_out(s)}, stored balance {balance(s, cfg['storage'])}")
    for entry in s["log"]:
        print("  ", *entry)
    return s


BOTH_READ = ("S1", "S2", "S1", "S1")          # both read, then S1 writes and commits
rc_row = show("read committed, balance row", {"level": "read committed", "storage": "row-abs"}, BOTH_READ)
assert paid_out(rc_row) == 2 * AMOUNT and balance(rc_row, "row-abs") == START - AMOUNT
si_row = show("snapshot, balance row", {"level": "snapshot", "storage": "row-abs"}, BOTH_READ)
assert paid_out(si_row) == AMOUNT and [e for e in si_row["log"] if e[1] == "abort"][0][2] == "row changed since snapshot"
assert [e for e in si_row["log"] if e[0] == "S2"][-2:] == [("S2", "read", 1), ("S2", "refuse", "not enough")]
si_ent = show("snapshot, entries", {"level": "snapshot", "storage": "entries"}, BOTH_READ)
assert paid_out(si_ent) == 2 * AMOUNT and balance(si_ent, "entries") == START - 2 * AMOUNT
assert not [e for e in si_ent["log"] if e[1] == "abort"]
se_ent = show("serializable, entries", {"level": "serializable", "storage": "entries"}, BOTH_READ + ("S2", "S2"))
assert paid_out(se_ent) == AMOUNT and balance(se_ent, "entries") == 1
assert [e for e in se_ent["log"] if e[0] == "S2"][-3:] == [("S2", "abort", "what it read has changed"),
                                                             ("S2", "read", 1), ("S2", "refuse", "not enough")]
lock_row = show("row lock, balance row", {"level": "read committed", "storage": "row-abs", "lock": True},
                ("S1", "S1", "S1"))
assert paid_out(lock_row) == AMOUNT and balance(lock_row, "row-abs") == 1
assert [e for e in lock_row["log"] if e[0] == "S2"] == [("S2", "read", 1), ("S2", "refuse", "not enough")]
lock = show("row lock, entries", {"level": "read committed", "storage": "entries", "lock": True}, ("S1", "S1", "S1"))
assert paid_out(lock) == AMOUNT and balance(lock, "entries") == 1
