import os
import random

from trie import (Node, insert, walk, search, starts_with, complete, WORDS, build, prefixes, ends,
                  insert_trace, walk_trace, collect_trace, longest_common_prefix)


def rand_words(rng, k=None, alpha="abc", maxlen=5):
    k = rng.randint(0, 8) if k is None else k
    return [''.join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen))) for _ in range(k)]


def test_example():
    root = build()
    assert search(root, "card") and search(root, "dot")
    assert not search(root, "car")          # a path, but no end mark
    assert starts_with(root, "car")
    assert not search(root, "cab") and not starts_with(root, "cab")
    assert not starts_with(root, "cow")
    assert complete(root, "car") == ["card", "care", "cart"]
    assert complete(root, "ca") == ["card", "care", "cart", "cat"]
    assert complete(root, "do") == ["dog", "dot"]
    assert complete(root, "x") == []


def test_edges():
    root = Node()
    assert not search(root, "a") and not starts_with(root, "a")
    assert complete(root, "a") == []
    assert search(root, "") is False        # nothing inserted, root has no mark
    assert starts_with(root, "") is True    # the empty prefix walks to the root, which always exists
    insert(root, "")
    assert search(root, "")
    insert(root, "ab")
    insert(root, "ab")                      # inserting twice changes nothing
    assert prefixes(root) == ["", "a", "ab"]
    assert search(root, "ab") and not search(root, "a")
    insert(root, "a")                       # a word inside another word gets its own mark
    assert search(root, "a") and search(root, "ab")


def test_random_against_set():
    rng = random.Random(7)
    for _ in range(3000):
        words = rand_words(rng)
        root = build(words)
        s = set(words)
        for _ in range(10):
            q = ''.join(rng.choice("abcd") for _ in range(rng.randint(1, 5)))
            assert search(root, q) == (q in s)
            assert starts_with(root, q) == any(w.startswith(q) for w in s)
            assert complete(root, q) == sorted(w for w in s if w.startswith(q))
        # one node per distinct non-empty prefix, and the marks are exactly the words
        assert len(prefixes(root)) - 1 == len({w[:i] for w in s for i in range(1, len(w) + 1)})
        assert ends(root) == sorted(s)


def test_lcp_against_commonprefix():
    rng = random.Random(3)
    assert longest_common_prefix(["card", "care", "cart"]) == "car"
    assert longest_common_prefix(["car", "card"]) == "car"
    assert longest_common_prefix(["dog", "cat"]) == ""
    for _ in range(3000):
        words = rand_words(rng, rng.randint(1, 6), "ab", 5)
        assert longest_common_prefix(words) == os.path.commonprefix(words)


# ---------- the exact traces the animations show ----------

def test_build_trace():
    root = Node()
    traces = [insert_trace(root, w) for w in WORDS]
    assert traces == [
        [("c", "new"), ("ca", "new"), ("car", "new"), ("card", "new")],
        [("c", "reuse"), ("ca", "reuse"), ("car", "reuse"), ("care", "new")],
        [("c", "reuse"), ("ca", "reuse"), ("car", "reuse"), ("cart", "new")],
        [("c", "reuse"), ("ca", "reuse"), ("cat", "new")],
        [("d", "new"), ("do", "new"), ("dog", "new")],
        [("d", "reuse"), ("do", "reuse"), ("dot", "new")],
    ]
    assert prefixes(root) == prefixes(build())
    letters = sum(len(w) for w in WORDS)
    nodes = len(prefixes(root)) - 1
    assert (letters, nodes) == (21, 11)
    assert ends(root) == ["card", "care", "cart", "cat", "dog", "dot"]


def test_search_traces():
    root = build()
    assert walk_trace(root, "card") == (["", "c", "ca", "car", "card"], "word")
    assert walk_trace(root, "cow") == (["", "c"], "missing")
    assert walk_trace(root, "car") == (["", "c", "ca", "car"], "no mark")
    assert walk_trace(root, "cab") == (["", "c", "ca"], "missing")


def test_collect_trace():
    root = build()
    assert collect_trace(root, "car") == (["car", "card", "care", "cart"], ["card", "care", "cart"])
