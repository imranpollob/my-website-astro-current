import random
from collections import OrderedDict

from solution import (
    ForgetfulCache,
    LRUCache,
    RowCache,
    TableRowCache,
    chain,
    chain_back,
    run,
    trace_chain,
    trace_row,
    trace_writes,
)

RUNGS = [RowCache, TableRowCache, LRUCache]


class Reference:
    """An independent check built on collections.OrderedDict."""

    def __init__(self, capacity):
        self.capacity, self.d = capacity, OrderedDict()

    def get(self, key):
        if key not in self.d:
            return -1
        self.d.move_to_end(key)
        return self.d[key]

    def put(self, key, value):
        self.d[key] = value
        self.d.move_to_end(key)
        if len(self.d) > self.capacity:
            self.d.popitem(last=False)


def P(k, v):
    return ("put", k, v)


def G(k):
    return ("get", k)


# the example every card walks
STORY = [P(1, 10), P(2, 20), P(3, 30), G(1), P(4, 40), G(1), P(5, 50), P(1, 15), G(3)]


def test_official_example():
    ops = [P(1, 1), P(2, 2), G(1), P(3, 3), G(2), P(4, 4), G(1), G(3), G(4)]
    for cls in RUNGS + [Reference]:
        assert run(cls, 2, ops) == [1, -1, -1, 3, 4], cls


def test_story_answers_and_order():
    assert trace_chain(3, STORY) == [
        (None, [1]),
        (None, [1, 2]),
        (None, [1, 2, 3]),
        (10, [2, 3, 1]),
        (None, [3, 1, 4]),  # key 2 leaves, not the first key put in
        (10, [3, 4, 1]),
        (None, [4, 1, 5]),
        (None, [4, 5, 1]),
        (-1, [4, 5, 1]),
    ]
    for cls in RUNGS + [Reference]:
        assert run(cls, 3, STORY) == [10, 10, -1], cls
    assert run(LRUCache, 3, STORY[:8] + [G(1), G(2)]) == [10, 10, 15, -1]


def test_walk_arrow_changes():
    w = trace_writes(3, STORY)
    # get(1) on 3, 1, 4: two writes unhook it, four add it at the new end
    assert w[5] == [
        (3, "next", 4),
        (4, "prev", 3),
        (1, "prev", 4),
        (1, "next", "new"),
        (4, "next", 1),
        ("new", "prev", 1),
    ]
    # put(5, 50) on 3, 4, 1: four writes add it, two unhook the oldest, key 3
    assert w[6] == [
        (5, "prev", 1),
        (5, "next", "new"),
        (1, "next", 5),
        ("new", "prev", 5),
        ("old", "next", 4),
        (4, "prev", "old"),
    ]
    # put(1, 15) on 4, 1, 5: unhook the old box, add a fresh one
    assert w[7] == [
        (4, "next", 5),
        (5, "prev", 4),
        (1, "prev", 5),
        (1, "next", "new"),
        (5, "next", 1),
        ("new", "prev", 1),
    ]
    assert w[8] == []  # a miss changes nothing


def test_row_walk():
    assert trace_row(3, STORY[:5], 1) == ([3, 1], [4])


def test_capacity_one():
    ops = [P(1, 1), P(2, 2), G(1), G(2), P(2, 5), G(2), P(3, 3), G(2), G(3)]
    for cls in RUNGS + [Reference]:
        assert run(cls, 1, ops) == [-1, 2, 5, -1, 3], cls


def test_update_refreshes_and_evicts_nothing():
    ops = [P(1, 1), P(2, 2), P(1, 9), P(3, 3), G(1), G(2), G(3)]
    for cls in RUNGS + [Reference]:
        assert run(cls, 2, ops) == [9, -1, 3], cls


def test_missing_key_changes_nothing():
    ops = [P(1, 1), P(2, 2), G(7), P(3, 3), G(1), G(2)]
    for cls in RUNGS + [Reference]:
        assert run(cls, 2, ops) == [-1, -1, 2], cls


def test_zero_key_and_value():
    for cls in RUNGS + [Reference]:
        assert run(cls, 2, [P(0, 0), G(0), P(1, 0), G(1), G(0)]) == [0, 0, 0], cls


def test_quiz_examples():
    a, b, c = 1, 2, 3
    assert run(LRUCache, 2, [P(a, 1), P(b, 2), G(a), P(c, 3), G(a), G(b)]) == [1, 1, -1]
    assert run(LRUCache, 1, [P(1, 1), P(2, 2), G(1)]) == [-1]


def test_forgetful_bug():
    ops = STORY[:5]
    cache = ForgetfulCache(3)
    for op in ops:
        cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
    assert chain(cache) == [3, 1, 4]  # the chain looks right
    assert sorted(cache.nodes) == [1, 2, 3, 4]  # the table still holds key 2
    assert cache.get(2) == 20  # the right answer is -1
    assert run(LRUCache, 3, ops + [G(2)]) == [10, -1]
    # and the table now counts four, so updating a key evicts though nothing was added
    cache = ForgetfulCache(3)
    for op in ops + [P(1, 15)]:
        cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
    assert chain(cache) == [4, 1]


def test_forgetful_card_in_order():
    """The watch out card asks for key 2 first, then updates that same key."""
    cache = ForgetfulCache(3)
    for op in STORY[:5]:
        cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
    assert len(cache.nodes) == 4 and cache.get(2) == 20
    assert chain(cache) == chain_back(cache) == [3, 1, 4, 2]  # the dropped box is hooked back in
    cache.put(2, 25)
    assert chain(cache) == chain_back(cache) == [1, 4, 2]  # key 3 is thrown out although nothing was added
    assert cache.get(2) == 25


def test_random_against_reference():
    rng = random.Random(146)
    for _ in range(3000):
        capacity = rng.randint(1, 6)
        keys = rng.randint(1, 9)
        ops = [
            P(rng.randrange(keys), rng.randrange(100)) if rng.random() < 0.55 else G(rng.randrange(keys))
            for _ in range(rng.randint(1, 60))
        ]
        want = run(Reference, capacity, ops)
        for cls in RUNGS:
            assert run(cls, capacity, ops) == want, (cls, capacity, ops)
        trace_chain(capacity, ops)  # both directions of the chain agree with the table


class Counted:
    """A key that counts how often it is compared."""

    seen = 0

    def __init__(self, k):
        self.k = k

    def __eq__(self, other):
        Counted.seen += 1
        return self.k == other.k

    __hash__ = None


def test_row_work_on_a_full_cache():
    n = 3000
    for i in (0, 1500, 2999):
        cache = RowCache(n)
        cache.row = [[Counted(k), k] for k in range(n)]
        Counted.seen = 0
        assert cache.get(Counted(i)) == i
        reads, slides = Counted.seen, n - 1 - i  # list.pop(i) moves every later item
        assert reads + slides == n


def test_chain_never_changes_more_than_six_arrows():
    rng = random.Random(7)
    ops = [P(rng.randrange(9), 1) if rng.random() < 0.6 else G(rng.randrange(9)) for _ in range(3000)]
    writes = trace_writes(4, ops)
    assert max(len(w) for w in writes) == 6


def test_real_limits():
    n, calls = 3000, 200_000
    assert n * calls == 600_000_000
    assert 6 * calls == 1_200_000
