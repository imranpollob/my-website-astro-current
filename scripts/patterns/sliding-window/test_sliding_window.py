import random
from sliding_window import max_window_sum, longest_unique

NUMS, K = [3, 1, 4, 6, 2, 5, 1], 3
WORD = "abcbade"


def brute_window(nums, k):
    return max(sum(nums[i:i + k]) for i in range(len(nums) - k + 1))


def brute_unique(s):
    return max((j - i for i in range(len(s)) for j in range(i, len(s) + 1)
                if len(set(s[i:j])) == j - i), default=0)


def test_examples():
    assert max_window_sum(NUMS, K) == 13
    assert longest_unique(WORD) == 5


def test_edges():
    assert max_window_sum([7], 1) == 7
    assert max_window_sum([2, -1, 3], 3) == 4
    assert max_window_sum([-5, -2, -9], 1) == -2
    assert longest_unique("") == 0
    assert longest_unique("a") == 1
    assert longest_unique("aaaa") == 1
    assert longest_unique("abcd") == 4


def test_random_fixed_against_brute():
    rng = random.Random(1)
    for _ in range(3000):
        n = rng.randint(1, 14)
        nums = [rng.randint(-20, 20) for _ in range(n)]
        k = rng.randint(1, n)
        assert max_window_sum(nums, k) == brute_window(nums, k)


def test_random_unique_against_brute():
    rng = random.Random(2)
    for _ in range(3000):
        s = "".join(rng.choice("abcde") for _ in range(rng.randint(0, 14)))
        assert longest_unique(s) == brute_unique(s)


def test_fixed_trace():
    # the walk on the card: window sums 8, 11, 12, 13, 8; best 13 at positions 3 to 5
    total = sum(NUMS[:K]); sums = [total]; changes = []
    for right in range(K, len(NUMS)):
        changes.append((NUMS[right], NUMS[right - K]))
        total += NUMS[right] - NUMS[right - K]
        sums.append(total)
    assert sums == [8, 11, 12, 13, 8]
    assert changes == [(6, 3), (2, 1), (5, 4), (1, 6)]


def test_unique_trace():
    # the walk on the card: (right, letter, letters dropped, window after, best)
    seen, left, best, steps = set(), 0, 0, []
    for right, ch in enumerate(WORD):
        dropped = []
        while ch in seen:
            seen.remove(WORD[left]); dropped.append(WORD[left]); left += 1
        seen.add(ch)
        best = max(best, right - left + 1)
        steps.append((ch, "".join(dropped), WORD[left:right + 1], best))
    assert steps == [("a", "", "a", 1), ("b", "", "ab", 2), ("c", "", "abc", 3),
                     ("b", "ab", "cb", 3), ("a", "", "cba", 3), ("d", "", "cbad", 4),
                     ("e", "", "cbade", 5)]


def test_cost_numbers():
    # numbers quoted on the cost cards
    n, k = 100_000, 1_000
    assert (n - k + 1) * k == 99_001_000          # every window from scratch: about a hundred million
    assert k + 2 * (n - k) == 199_000             # sliding: under two hundred thousand
    assert n * (n + 1) // 2 == 5_000_050_000      # every stretch of letters: about five billion
    assert (7 - 3 + 1) * 3 == 15                  # the example: five windows, fifteen additions
