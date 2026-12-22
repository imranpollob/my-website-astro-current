import random

import pytest

import solution
from solution import (CappedTwitter, LogTwitter, SortTwitter, Twitter, trace_heap, trace_log,
                      trace_sort)

CLASSES = [LogTwitter, SortTwitter, Twitter, CappedTwitter]

# The example the walks use, oldest post first. User names stand for user ids.
ANA, BEN, CAL, DEE, EVE = 1, 2, 3, 4, 5
TIMELINE = [(BEN, 52), (ANA, 17), (CAL, 88), (BEN, 24), (CAL, 61), (ANA, 93), (BEN, 35), (DEE, 70),
            (BEN, 46), (ANA, 29), (CAL, 12), (CAL, 75), (BEN, 58), (CAL, 31), (ANA, 64), (DEE, 99)]
FEED = [64, 31, 58, 75, 12, 29, 46, 35, 93, 61]


def example(cls):
    tw = cls()
    tw.follow(ANA, BEN)
    tw.follow(ANA, CAL)
    for user, tid in TIMELINE:
        tw.postTweet(user, tid)
    return tw


def brute(posts, follows, user):
    """The statement read literally: every post by the user or a followee, newest first, ten."""
    return [tid for author, tid in posts[::-1] if author == user or author in follows.get(user, ())][:10]


@pytest.mark.parametrize("cls", CLASSES)
def test_official_example(cls):
    tw = cls()
    tw.postTweet(1, 5)
    assert tw.getNewsFeed(1) == [5]
    tw.follow(1, 2)
    tw.postTweet(2, 6)
    assert tw.getNewsFeed(1) == [6, 5]
    tw.unfollow(1, 2)
    assert tw.getNewsFeed(1) == [5]


@pytest.mark.parametrize("cls", CLASSES)
def test_edge_cases(cls):
    tw = cls()
    assert tw.getNewsFeed(7) == []                  # unknown user
    tw.unfollow(7, 8)                               # never followed: no error
    tw.follow(7, 8)
    assert tw.getNewsFeed(7) == []                  # followee with no posts
    tw.postTweet(8, 0)                              # tweet id zero
    tw.postTweet(7, 10000)
    assert tw.getNewsFeed(7) == [10000, 0]          # own post shows without following yourself
    tw.follow(7, 8)                                 # following twice changes nothing
    assert tw.getNewsFeed(7) == [10000, 0]
    tw.unfollow(7, 8)                               # one unfollow removes a double follow
    assert tw.getNewsFeed(7) == [10000]
    assert tw.getNewsFeed(8) == [0]                 # follow is one way


@pytest.mark.parametrize("cls", CLASSES)
def test_follow_brings_older_posts(cls):
    tw = cls()
    tw.postTweet(2, 11)
    tw.postTweet(1, 12)
    assert tw.getNewsFeed(1) == [12]
    tw.follow(1, 2)
    assert tw.getNewsFeed(1) == [12, 11]


@pytest.mark.parametrize("cls", CLASSES)
def test_at_most_ten(cls):
    tw = cls()
    for k in range(25):
        tw.postTweet(1, k)
    assert tw.getNewsFeed(1) == list(range(24, 14, -1))


@pytest.mark.parametrize("cls", CLASSES)
def test_walk_example(cls):
    assert example(cls).getNewsFeed(ANA) == FEED


def test_problem_card_example():
    posts = [(CAL, 61), (BEN, 46), (DEE, 70), (ANA, 29), (BEN, 58)]
    for cls in CLASSES:
        tw = cls()
        tw.follow(ANA, BEN)
        for u, t in posts:
            tw.postTweet(u, t)
        assert tw.getNewsFeed(ANA) == [58, 29, 46]
        tw.follow(ANA, CAL)
        assert tw.getNewsFeed(ANA) == [58, 29, 46, 61]
        tw.unfollow(ANA, BEN)
        assert tw.getNewsFeed(ANA) == [29, 61]


def test_log_walk_trace():
    read = trace_log(example(LogTwitter), ANA)
    assert len(read) == 12
    assert [tid for _, tid, kept in read if kept] == FEED
    assert [tid for _, tid, kept in read if not kept] == [99, 70]


def test_sort_walk_trace():
    posts = trace_sort(example(SortTwitter), ANA)
    assert [tid for _, tid, _ in posts] == FEED + [24, 88, 17, 52]


def test_heap_walk_trace():
    steps = trace_heap(example(Twitter), ANA)
    assert [(tid, pushed) for tid, _, pushed, _ in steps] == [
        (64, 29), (31, 75), (58, 46), (75, 12), (12, 61),
        (29, 93), (46, 35), (35, 24), (93, 17), (61, 88)]
    assert [tid for tid, *_ in steps] == FEED
    assert [t for t, _ in steps[4][3]] == [29, 46, 61]
    assert [t for t, _ in steps[-1][3]] == [24, 88, 17]


def test_sorting_by_id_passes_the_first_example_but_is_wrong():
    assert sorted([5, 6], reverse=True) == [6, 5]
    assert sorted(FEED, reverse=True) != FEED
    assert sorted(t for _, t in TIMELINE if t in (93, 64)) == [64, 93]
    assert FEED.index(64) < FEED.index(93)


def test_quiet_feed_reads_the_whole_log():
    """10,000 posts and 20,000 feeds fit the limits of 30,000 calls and ids up to 10,000."""
    tw = LogTwitter()
    tw.postTweet(1, 0)
    for k in range(1, 10000):
        tw.postTweet(2 + k % 499, k)
    assert len(trace_log(tw, 1)) == 10000
    assert 10000 + 20000 == 30000 and 20000 * 10000 == 200_000_000


def busy(cls):
    """500 users with 20 posts each; user 1 follows the other 499."""
    tw = cls()
    for u in range(2, 501):
        tw.follow(1, u)
    for k in range(10000):
        tw.postTweet(1 + k % 500, k)
    return tw


def test_busy_feed_counts(monkeypatch):
    assert len(trace_sort(busy(SortTwitter), 1)) == 10000
    tw = busy(Twitter)
    entered = [0]

    def counting_heapify(h):
        entered[0] += len(h)
        solution.__dict__["_real_heapify"](h)

    def counting_push(h, item):
        entered[0] += 1
        solution.__dict__["_real_push"](h, item)

    monkeypatch.setitem(solution.__dict__, "_real_heapify", solution.heapify)
    monkeypatch.setitem(solution.__dict__, "_real_push", solution.heappush)
    monkeypatch.setattr(solution, "heapify", counting_heapify)
    monkeypatch.setattr(solution, "heappush", counting_push)
    assert tw.getNewsFeed(1) == list(range(9999, 9989, -1))
    assert entered[0] == 510


def test_cap_keeps_ten_per_user():
    tw = busy(CappedTwitter)
    assert sum(len(v) for v in tw.tweets.values()) == 5000
    assert tw.getNewsFeed(1) == list(range(9999, 9989, -1))


def test_random_against_brute_force():
    rng = random.Random(355)
    feeds = 0
    for _ in range(1500):
        users = rng.randint(1, 6)
        tws = [cls() for cls in CLASSES]
        posts, follows = [], {}
        ids = rng.sample(range(10001), 120)
        for _ in range(rng.randint(5, 120)):
            op = rng.choices(["post", "feed", "follow", "unfollow"], [6, 3, 2, 1])[0]
            a, b = rng.randint(1, users), rng.randint(1, users)
            if op == "post" and ids:
                tid = ids.pop()
                posts.append((a, tid))
                for tw in tws:
                    tw.postTweet(a, tid)
            elif op == "feed":
                want = brute(posts, follows, a)
                for tw in tws:
                    assert tw.getNewsFeed(a) == want, (type(tw).__name__, posts, follows, a)
                assert [s[0] for s in trace_heap(tws[2], a)] == want
                assert [p[1] for p in trace_sort(tws[1], a)[:10]] == want
                assert [t for _, t, k in trace_log(tws[0], a) if k] == want
                feeds += 1
            elif op == "follow" and a != b:
                follows.setdefault(a, set()).add(b)
                for tw in tws:
                    tw.follow(a, b)
            elif op == "unfollow" and a != b:
                follows.get(a, set()).discard(b)
                for tw in tws:
                    tw.unfollow(a, b)
    assert feeds > 1000
