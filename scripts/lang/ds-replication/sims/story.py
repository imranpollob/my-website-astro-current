"""The scenes the cards show, played out step by step."""
from _replica import Replica, balance, most_caught_up


def dep(user, amount):
    return ("deposit", user, amount, None)


# 1. The deposit that vanished: the leader answers "done" before the copy leaves.
def vanished():
    s1, s2 = Replica("S1"), Replica("S2")
    s1.log.append(dep("Alice", 5))          # saved on the leader, client told "done"
    before = balance(s1.log, "Alice")
    s1.up = False                           # dies before sending the entry
    after = balance(s2.log, "Alice")        # S2 takes over
    return before, after


# 2. Waiting for one named follower, or for either of two, when S2 is down.
def stall(wait_for, down=("S2",)):
    s1 = Replica("S1")
    followers = {n: Replica(n, up=n not in down) for n in ("S2", "S3")}
    confirmed = 0
    for i in range(3):
        s1.log.append(dep("Bob", 1))
        got = []
        for name, f in followers.items():
            if f.up:
                f.follow(s1, len(s1.log))
                got.append(name)
        confirmed += any(n in wait_for for n in got)
    return confirmed, len(s1.log)


# 3. Failover walk on the exchange's ledger. Replication is asynchronous.
LEDGER = [dep("Carol", 3), dep("Bob", 2), ("trade", "Bob", 1, "Carol"), dep("Alice", 5), ("trade", "Alice", 2, "Bob")]
HAVE = {"S2": 3, "S3": 2}


def failover():
    s1 = Replica("S1", list(LEDGER))
    s2, s3 = Replica("S2"), Replica("S3")
    s2.follow(s1, HAVE["S2"])
    s3.follow(s1, HAVE["S3"])
    s1.up = False
    new = most_caught_up([s2, s3])
    lost = s1.log[len(new.log):]
    s3.follow(new, len(new.log))
    return new.name, lost, len(s3.log)


# 4. Deposits can be read from the chain again (credited once per chain id); trades cannot.
def rebuild():
    _, lost, _ = failover()
    on_chain = [e for e in lost if e[0] == "deposit"]
    gone = [e for e in lost if e[0] != "deposit"]
    credited, ids = list(LEDGER[:HAVE["S2"]]), set()
    for e in on_chain + on_chain:           # a rescan may see the same deposit twice
        key = ("tx-hash-of-" + e[1], 0)     # stands for (transaction hash, place of the log in its receipt)
        if key not in ids:
            ids.add(key)
            credited.append(e)
    return credited, on_chain, gone


# 5. Split brain: the old leader was only cut off.
def split_brain():
    s1 = Replica("S1", [dep("Alice", 5)])
    s2 = Replica("S2")
    s2.follow(s1, 1)
    # the link between them is cut; S2 is promoted while S1 keeps serving
    paid = 0
    for leader in (s1, s2):
        if balance(leader.log, "Alice") >= 5:
            leader.log.append(("withdraw", "Alice", 5, leader.name))
            paid += 5
    return s1.log, s2.log, paid


# 6. Three chain nodes; Alice's payment is in block 999.
HEADS = {"N1": 1000, "N2": 1000, "N3": 997}
TX_BLOCK = 999
SLOT_SECONDS = 12                          # ethereum.org, "Blocks", at the time of writing


def behind():
    """Blocks and, at least, seconds by which the slowest node trails the head."""
    blocks = max(HEADS.values()) - min(HEADS.values())
    return blocks, blocks * SLOT_SECONDS


def receipts():
    """A receipt exists only on a node that has the block holding the transaction."""
    return {n: (TX_BLOCK if h >= TX_BLOCK else None) for n, h in HEADS.items()}


if __name__ == "__main__":
    before, after = vanished()
    assert (before, after) == (5, 0)
    print(f"vanished: Alice saw {before}, after failover {after}")

    assert stall(("S2",)) == (0, 3)
    assert stall(("S2", "S3")) == (3, 3)
    assert stall(("S2", "S3"), down=("S2", "S3")) == (0, 3)
    print("stall: waiting for S2 only, S2 down: confirmed 0 of 3")
    print("stall: waiting for either of S2 and S3, S2 down: confirmed 3 of 3")

    name, lost, s3_len = failover()
    assert name == "S2" and len(lost) == 2 and s3_len == 3
    assert [e[0] for e in lost] == ["deposit", "trade"] and lost[0][1:3] == ("Alice", 5)
    print(f"failover: entries leader {len(LEDGER)}, S2 {HAVE['S2']}, S3 {HAVE['S3']}; promote {name}; lost {len(lost)}")

    credited, on_chain, gone = rebuild()
    assert balance(credited, "Alice") == 5 and len(on_chain) == 1 and len(gone) == 1
    print(f"rebuild: Alice's deposit credited once again; trade gone for good: {len(gone)}")

    a, b, paid = split_brain()
    assert a[:1] == b[:1] and a != b and paid == 10
    print(f"split brain: logs share 1 entry then differ; Alice had 5 and took out {paid}")

    got = receipts()
    assert got == {"N1": 999, "N2": 999, "N3": None}
    for n, h in HEADS.items():
        print(f"chain: {n} at {h}: receipt {'in block ' + str(got[n]) if got[n] else 'none yet'}")
    assert behind() == (3, 36)
    print(f"chain: {behind()[0]} blocks behind, {SLOT_SECONDS} s slots: at least {behind()[1]} s")
