import random

from solution import trap, trap_arrays, trap_brute


def test_examples_and_edges():
    cases = [([0,1,0,2,1,0,1,3,2,1,2,1], 6), ([4,2,0,3,2,5], 9),
             ([3,0,2,0,4], 7), ([], 0), ([0], 0), ([3,3,3], 0),
             ([4,0,4], 4), ([1,2,3], 0), ([3,2,1], 0), ([0,5,0], 0)]
    for heights, expected in cases:
        for solve in (trap_brute, trap_arrays, trap):
            assert solve(heights) == expected


def test_random():
    rng = random.Random(42)
    for _ in range(2000):
        heights = [rng.randrange(11) for _ in range(rng.randrange(25))]
        assert trap_arrays(heights) == trap_brute(heights) == trap(heights)


def test_walk_trace():
    h = [3, 0, 2, 0, 4]
    assert [min(max(h[:i + 1]), max(h[i:])) - h[i] for i in range(len(h))] == [0, 3, 1, 3, 0]
