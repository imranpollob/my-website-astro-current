"""The walks on the cards: a write to three of five, a read of three others, a read that misses,
a failed write that shows up and then vanishes, and a sloppy quorum."""
from _quorum import fresh, read, servers, write

N = 5
WRITE = ["S1", "S2", "S3"]      # S4 and S5 are down while the write runs
READ = ["S3", "S4", "S5"]


def quorum_walk():
    store = fresh(N)
    write(store, WRITE, 2, "new")
    answers = {s: store[s] for s in READ}
    newest = read(store, READ)
    stale = [s for s in READ if store[s][0] < newest[0]]
    write(store, stale, *newest)                     # read repair
    return answers, newest, stale, store


def miss():
    """W = 2, R = 2: the read lands on servers the write never reached."""
    store = fresh(N)
    write(store, ["S1", "S2"], 2, "new")
    return {s: store[s] for s in ("S4", "S5")}, read(store, ["S4", "S5"])


def failed_write(repair):
    """N = 3, W = 2, R = 2. The write reaches only S1, so it is reported failed."""
    store = fresh(3)
    write(store, ["S1"], 2, "new")
    first = read(store, ["S1", "S2"])
    if repair:                                       # write the newest back before answering
        write(store, ["S2"], *first)
    second = read(store, ["S2", "S3"])
    return first, second


def sloppy():
    """Home servers S1 S2 S3, stand-in S4. S1 and S2 are cut off while the write runs."""
    store = fresh(4)
    write(store, ["S3", "S4"], 2, "new")             # two acknowledgements, so the write succeeds
    before = read(store, ["S1", "S2"])               # the cut heals, the note is not delivered yet
    write(store, ["S1"], *store["S4"])               # the stand-in hands the write back
    after = read(store, ["S1", "S2"])
    return before, after


answers, newest, stale, store = quorum_walk()
assert [answers[s][0] for s in READ] == [2, 1, 1] and newest[0] == 2 and stale == ["S4", "S5"]
assert sum(1 for v, _ in answers.values() if v == 1) > len(READ) // 2    # a vote would pick the old one
assert all(store[s][0] == 2 for s in servers(N))
assert set(WRITE) & set(READ) == {"S3"}
print("read answers:", " ".join(f"{s}=v{answers[s][0]}" for s in READ), "-> newest v%d" % newest[0])

got, value = miss()
assert value[0] == 1
print("write 2 read 2 of five:", "read sees v%d" % value[0])

first, second = failed_write(False)
assert (first[0], second[0]) == (2, 1)
print("failed write, no repair: first read v%d, next read v%d" % (first[0], second[0]))
first, second = failed_write(True)
assert (first[0], second[0]) == (2, 2)
print("failed write, repair first: first read v%d, next read v%d" % (first[0], second[0]))

before, after = sloppy()
assert (before[0], after[0]) == (1, 2)
print("sloppy quorum: read before handoff v%d, after v%d" % (before[0], after[0]))
