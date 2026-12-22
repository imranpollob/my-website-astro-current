"""LeetCode 355, Design Twitter: three rungs, a memory saving, and the traces the figures draw.

LeetCodeTwitter rungs, slowest first:
  LogTwitter   one log of every post, read from the newest line.
  SortTwitter  one list per user; collect every followed post, sort, keep ten.
  Twitter      one list per user; a heap holds each followed user's next post.
CappedTwitter is Twitter keeping only the newest ten posts of each user.
"""
from collections import defaultdict
from heapq import heapify, heappop, heappush


class LogTwitter:
    def __init__(self):
        self.log = []
        self.follows = defaultdict(set)

    def postTweet(self, userId, tweetId):
        self.log.append((userId, tweetId))

    def getNewsFeed(self, userId):
        feed = []
        for author, tweetId in reversed(self.log):
            if author == userId or author in self.follows[userId]:
                feed.append(tweetId)
                if len(feed) == 10:
                    break
        return feed

    def follow(self, followerId, followeeId):
        self.follows[followerId].add(followeeId)

    def unfollow(self, followerId, followeeId):
        self.follows[followerId].discard(followeeId)


class SortTwitter:
    def __init__(self):
        self.clock = 0
        self.tweets = defaultdict(list)
        self.follows = defaultdict(set)

    def postTweet(self, userId, tweetId):
        self.tweets[userId].append((self.clock, tweetId))
        self.clock += 1

    def getNewsFeed(self, userId):
        posts = []
        for u in self.follows[userId] | {userId}:
            posts.extend(self.tweets[u])
        posts.sort(reverse=True)
        return [tweetId for _, tweetId in posts[:10]]

    def follow(self, followerId, followeeId):
        self.follows[followerId].add(followeeId)

    def unfollow(self, followerId, followeeId):
        self.follows[followerId].discard(followeeId)


class Twitter:
    def __init__(self):
        self.clock = 0
        self.tweets = defaultdict(list)
        self.follows = defaultdict(set)

    def postTweet(self, userId, tweetId):
        post = (self.clock, tweetId)
        self.tweets[userId].append(post)
        self.clock += 1

    def getNewsFeed(self, userId):
        heap = []
        who = self.follows[userId] | {userId}
        for u in who:
            ts = self.tweets[u]
            if ts:
                i = len(ts) - 1
                t, tid = ts[i]
                heap.append((-t, tid, u, i))
        heapify(heap)
        feed = []
        while heap and len(feed) < 10:
            _, tid, u, i = heappop(heap)
            feed.append(tid)
            if i > 0:
                t, tid = self.tweets[u][i - 1]
                heappush(heap, (-t, tid, u, i - 1))
        return feed

    def follow(self, followerId, followeeId):
        self.follows[followerId].add(followeeId)

    def unfollow(self, followerId, followeeId):
        following = self.follows[followerId]
        following.discard(followeeId)


class CappedTwitter(Twitter):
    """A post with ten newer posts by the same user can never be in any feed, so drop it."""

    def postTweet(self, userId, tweetId):
        super().postTweet(userId, tweetId)
        if len(self.tweets[userId]) > 10:
            del self.tweets[userId][0]


# ---------- traces for the figures (each is checked against the real classes in the tests) ----------

def trace_log(tw, userId):
    """Lines a LogTwitter feed reads, newest first: (author, tweetId, kept)."""
    read, kept = [], 0
    for author, tweetId in reversed(tw.log):
        take = author == userId or author in tw.follows[userId]
        read.append((author, tweetId, take))
        kept += take
        if kept == 10:
            break
    return read


def trace_sort(tw, userId):
    """Every post a SortTwitter feed collects, sorted newest first: (time, tweetId, author)."""
    posts = []
    for u in tw.follows[userId] | {userId}:
        posts.extend((t, tweetId, u) for t, tweetId in tw.tweets[u])
    posts.sort(reverse=True)
    return posts


def trace_heap(tw, userId):
    """One entry per pop of Twitter.getNewsFeed: (tweetId, author, pushed tweetId or None, heap after)."""
    heap = []
    for u in tw.follows[userId] | {userId}:
        ts = tw.tweets[u]
        if ts:
            i = len(ts) - 1
            t, tid = ts[i]
            heap.append((-t, tid, u, i))
    heapify(heap)
    steps = []
    while heap and len(steps) < 10:
        _, tid, u, i = heappop(heap)
        pushed = None
        if i > 0:
            t, pushed = tw.tweets[u][i - 1]
            heappush(heap, (-t, pushed, u, i - 1))
        steps.append((tid, u, pushed, [(e[1], e[2]) for e in sorted(heap)]))
    return steps
