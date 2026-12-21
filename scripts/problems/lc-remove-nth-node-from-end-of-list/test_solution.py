import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (ListNode, build, gap_trace, remove_brute, remove_nth_from_end,  # noqa: E402
                      remove_two_pass, to_list, two_pass_trace)

EX = [6, 2, 9, 4, 7, 3, 8]  # the short's example, n = 3
RUNGS = [remove_brute, remove_two_pass, remove_nth_from_end]


def run(f, vals, n):
    return to_list(f(build(vals), n))


def test_official_examples():
    for f in RUNGS:
        assert run(f, [1, 2, 3, 4, 5], 2) == [1, 2, 3, 5]
        assert run(f, [1], 1) == []
        assert run(f, [1, 2], 1) == [1]


def test_our_example():
    for f in RUNGS:
        assert run(f, EX, 3) == [6, 2, 9, 4, 3, 8]
    # cover and problem cards: counting from the end, 8 is first, 3 is second, 7 is third
    assert EX[::-1][:3] == [8, 3, 7]
    assert len(EX) - 3 + 1 == 5 and EX[4] == 7


def test_edges():
    for f in RUNGS:
        assert run(f, [5, 1, 4], 3) == [1, 4]          # the first node goes
        assert run(f, [5, 1, 4], 1) == [5, 1]          # the last node goes
        assert run(f, [5, 1, 4], 2) == [5, 4]
        assert run(f, [7, 7, 7], 2) == [7, 7]          # equal values: the right node is cut
        assert run(f, [0], 1) == []
        assert run(f, [3, 0], 2) == [0]


def test_cuts_the_right_node_by_identity():
    for f in RUNGS:
        for size in range(1, 8):
            for n in range(1, size + 1):
                head = build(list(range(size)))
                nodes = []
                node = head
                while node:
                    nodes.append(node)
                    node = node.next
                out = f(head, n)
                kept = []
                while out:
                    kept.append(out)
                    out = out.next
                assert kept == [x for i, x in enumerate(nodes) if i != size - n]


def test_two_pass_trace():
    t = two_pass_trace(7, 3)
    assert t["counts"] == [1, 2, 3, 4, 5, 6, 7]
    assert t["walk"] == [1, 2, 3, 4] and t["stop"] == 4 and t["target"] == 5
    assert EX[t["stop"] - 1] == 4 and EX[t["target"] - 1] == 7


def test_gap_trace():
    t = gap_trace(7, 3)
    assert t["head_start"] == [(0, 0), (1, 0), (2, 0), (3, 0)]
    assert t["together"] == [(4, 1), (5, 2), (6, 3), (7, 4)]
    assert t["end"] == (7, 4) and t["target"] == 5
    # the gap never changes while they move together
    assert all(f - b == 3 for f, b in t["together"])
    assert EX[t["end"][1] - 1] == 4 and EX[t["target"] - 1] == 7


def test_first_node_trace():
    # the edge card: [5, 1, 4], n = 3. The front marker uses all its moves on the head start.
    t = gap_trace(3, 3)
    assert t["head_start"] == [(0, 0), (1, 0), (2, 0), (3, 0)]
    assert t["together"] == [] and t["end"] == (3, 0) and t["target"] == 1


def test_watch_out_stops_one_late():
    # the bug: loop while front (not front.next). back lands on the node to remove.
    def bug(vals, n):
        spare = ListNode(0, build(vals))
        back = front = spare
        for _ in range(n):
            front = front.next
        while front:
            front = front.next
            back = back.next
        return back
    for size in range(1, 9):
        for n in range(1, size + 1):
            vals = list(range(1, size + 1))
            landed = bug(vals, n)
            assert landed.val == size - n + 1          # the node to remove, with nobody pointing back at it
    assert bug(EX, 3).val == 7


def test_random_against_brute():
    rng = random.Random(19)
    for _ in range(3000):
        size = rng.randint(1, 30)
        vals = [rng.randint(0, 100) for _ in range(size)]
        n = rng.randint(1, size)
        want = vals[:size - n] + vals[size - n + 1:]
        assert run(remove_brute, vals, n) == want
        assert run(remove_two_pass, vals, n) == want
        assert run(remove_nth_from_end, vals, n) == want


def test_cost_numbers():
    # the cost card: pointer moves for the worst case, 30 nodes and n = 1
    size, n = 30, 1
    two_pass = size + (size - n)
    t = gap_trace(size, n)
    gap = len(t["head_start"]) - 1 + 2 * len(t["together"])
    assert two_pass == 59 and gap == 59
    # and for any size and n the two versions take the same number of moves
    for s in range(1, 31):
        for k in range(1, s + 1):
            t = gap_trace(s, k)
            assert s + (s - k) == (len(t["head_start"]) - 1) + 2 * len(t["together"])
