"""LeetCode 127, Word Ladder: every rung of the lc-word-ladder short, and the traces its figures show.

Each rung takes the start word, the end word and the word list, and returns the number of words in a
shortest ladder (start and end included), or 0 when there is none.
"""
import random
from collections import Counter, defaultdict, deque

START, END = "lake", "pond"
WORDS = ["bond", "lane", "band", "bake", "lend", "pond", "land", "bend", "bane"]


def one_apart(a, b):
    return sum(x != y for x, y in zip(a, b)) == 1


# ---------- rung 1: follow every ladder ----------
def try_every_ladder(begin, end, words):
    best = 0
    used = {begin}

    def climb(word, count):
        nonlocal best
        if word == end:
            best = count if best == 0 else min(best, count)
            return
        for other in words:
            if other not in used and one_apart(word, other):
                used.add(other)
                climb(other, count + 1)
                used.discard(other)

    climb(begin, 1)
    return best


# ---------- rung 2: breadth first search, comparing with the whole list ----------
def compare_with_all(begin, end, words):
    count, queue = {begin: 1}, deque([begin])
    while queue:
        word = queue.popleft()
        if word == end:
            return count[word]
        for other in words:
            if other not in count and one_apart(word, other):
                count[other] = count[word] + 1
                queue.append(other)
    return 0


# ---------- rung 3: breadth first search with pattern buckets (the code cards) ----------
def patterns(word):
    return [word[:i] + "*" + word[i + 1:]
            for i in range(len(word))]


def file_words(words):
    buckets = defaultdict(list)
    for word in words:
        for p in patterns(word):
            buckets[p].append(word)
    return buckets


def ladder_length(begin, end, words):
    buckets = file_words(words)
    count = {begin: 1}
    queue = deque([begin])
    while queue:
        word = queue.popleft()
        if word == end:
            return count[word]
        for p in patterns(word):
            for other in buckets.pop(p, []):
                if other not in count:
                    count[other] = count[word] + 1
                    queue.append(other)
    return 0


# ---------- rung 4: search from both ends ----------
def both_ends(begin, end, words):
    return both_ends_trace(begin, end, words)[0]


def both_ends_trace(begin, end, words):
    """(answer, rounds). Each round is (side, new words): the side that grew, 0 for the start and 1 for the end."""
    if end not in words:
        return 0, []
    buckets = file_words(words)
    seen, edge = [{begin}, {end}], [[begin], [end]]
    total, rounds = 2, []
    while edge[0] and edge[1]:
        side = 0 if len(edge[0]) <= len(edge[1]) else 1
        new = []
        for word in edge[side]:
            for p in patterns(word):
                for other in buckets.get(p, []):
                    if other in seen[1 - side]:
                        return total, rounds + [(side, [], (word, other))]
                    if other not in seen[side]:
                        seen[side].add(other)
                        new.append(other)
        edge[side] = new
        total += 1
        rounds.append((side, new, None))
    return 0, rounds


# ---------- traces and counts for the figures ----------
def all_ladders(begin, end, words):
    """Every ladder in the order try_every_ladder finds it, and how often it lands on each word."""
    ladders, lands = [], Counter()
    path = [begin]

    def climb(word):
        lands[word] += 1
        if word == end:
            ladders.append(list(path))
            return
        for other in words:
            if other not in path and one_apart(word, other):
                path.append(other)
                climb(other)
                path.pop()

    climb(begin)
    return ladders, lands


def walk_trace(begin, end, words):
    """One entry per word taken: (word, its number, [(pattern, state, [(other, is_new), ...]), ...]).
    state is 'open' the first time a bucket is opened, 'empty' if it was opened before or never filled."""
    buckets = file_words(words)
    count, queue, out = {begin: 1}, deque([begin]), []
    while queue:
        word = queue.popleft()
        if word == end:
            out.append((word, count[word], []))
            return out, count
        looks = []
        for p in patterns(word):
            state = "open" if p in buckets else "empty"
            inside = []
            for other in buckets.pop(p, []):
                new = other not in count
                if new:
                    count[other] = count[word] + 1
                    queue.append(other)
                inside.append((other, new))
            looks.append((p, state, inside))
        out.append((word, count[word], looks))
    return out, count


def compare_steps(begin, end, words):
    """How many times compare_with_all looks at a word of the list."""
    looks, count, queue = 0, {begin: 1}, deque([begin])
    while queue:
        word = queue.popleft()
        if word == end:
            break
        for other in words:
            looks += 1
            if other not in count and one_apart(word, other):
                count[other] = count[word] + 1
                queue.append(other)
    return looks


def bucket_steps(begin, end, words):
    """(entries filed, buckets asked for, entries read) in ladder_length."""
    filed = sum(len(w) for w in words)
    trace, _ = walk_trace(begin, end, words)
    asked = sum(len(looks) for _, _, looks in trace)
    read = sum(len(inside) for _, _, looks in trace for _, _, inside in looks)
    return filed, asked, read


def words_reached(begin, end, words):
    """Words given a number by ladder_length, and words reached by both_ends (start and end included)."""
    one = len(walk_trace(begin, end, words)[1])
    _, rounds = both_ends_trace(begin, end, words)
    return one, 2 + sum(len(new) for _, new, _ in rounds)


def full_list(size=5000, length=10, seed=1):
    """A connected list at the problem's limits, grown word by word. The end word is one the search takes last."""
    rnd = random.Random(seed)
    begin = "a" * length
    seen, order = {begin}, [begin]
    while len(order) <= size:
        w = rnd.choice(order)
        i = rnd.randrange(length)
        n = w[:i] + rnd.choice("abcdefghijklmnopqrstuvwxyz") + w[i + 1:]
        if n not in seen:
            seen.add(n)
            order.append(n)
    words = order[1:]
    _, count = walk_trace(begin, "", words)
    return begin, list(count)[-1], words


def made_up_list(size=5000, seed=1):
    """5,000 of the 7,776 five letter words made from a to f. The start and the end share no letter."""
    rnd = random.Random(seed)
    every = [a + b + c + d + e for a in "abcdef" for b in "abcdef" for c in "abcdef" for d in "abcdef" for e in "abcdef"]
    begin, end = "aaaaa", "fffff"
    pool = [w for w in every if w not in (begin, end)]
    return begin, end, rnd.sample(pool, size - 1) + [end]


def count_ladders(begin, end, words):
    """How many ladders try_every_ladder follows to the end, counted without storing them."""
    every = [begin] + [w for w in words if w != begin]
    near = [[j for j, b in enumerate(every) if one_apart(a, b)] for a in every]
    goal = every.index(end)

    def climb(at, used):
        if at == goal:
            return 1
        return sum(climb(j, used | 1 << j) for j in near[at] if not used >> j & 1)

    return climb(0, 1)


def grid_words(letters):
    """Every two letter word made from these letters, in order."""
    return [a + b for a in letters for b in letters]
