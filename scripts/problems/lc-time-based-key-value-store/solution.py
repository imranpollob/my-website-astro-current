"""LeetCode 981, Time Based Key-Value Store: save values with a time, ask what a key held at any time.

Constraints: 1 <= len(key), len(value) <= 100, lowercase letters and digits, 1 <= timestamp <= 10**7,
every set has a strictly larger timestamp than the set before it, at most 2 * 10**5 calls in all.

Three rungs with the same two calls:
    TimeMapDiary   one log of every save; get reads all of it
    TimeMapByKey   one list per key; get reads that list from the newest save
    TimeMap        one list per key; get halves it
"""
from collections import defaultdict


class TimeMapDiary:
    def __init__(self):
        self.lines = []

    def set(self, key, value, timestamp):
        self.lines.append((timestamp, key, value))

    def get(self, key, timestamp):
        answer = ""
        for time, saved_key, value in self.lines:
            if saved_key == key and time <= timestamp:
                answer = value
        return answer


class TimeMapByKey:
    def __init__(self):
        self.saves = defaultdict(list)

    def set(self, key, value, timestamp):
        self.saves[key].append((timestamp, value))

    def get(self, key, timestamp):
        for time, value in reversed(self.saves.get(key, [])):
            if time <= timestamp:
                return value
        return ""


class TimeMap:
    def __init__(self):
        self.saves = defaultdict(list)

    def set(self, key, value, timestamp):
        pair = (timestamp, value)
        self.saves[key].append(pair)

    def get(self, key, timestamp):
        saves = self.saves.get(key, [])
        low, high = 0, len(saves)
        while low < high:
            mid = (low + high) // 2
            if saves[mid][0] <= timestamp:
                low = mid + 1
            else:
                high = mid
        if low == 0:
            return ""
        return saves[low - 1][1]


# ---------- the slip shown on the "Watch out" card (wrong on purpose) ----------

class TimeMapNoEmptyCheck(TimeMap):
    """Wrong: steps back even when nothing sits before low, so index -1 reads the newest save."""

    def get(self, key, timestamp):
        saves = self.saves.get(key, [])
        low, high = 0, len(saves)
        while low < high:
            mid = (low + high) // 2
            if saves[mid][0] <= timestamp:
                low = mid + 1
            else:
                high = mid
        return saves[low - 1][1]


def run(cls, calls):
    """calls: ("set", key, value, time) or ("get", key, time). Returns the answers of the gets."""
    store, answers = cls(), []
    for call in calls:
        if call[0] == "set":
            store.set(*call[1:])
        else:
            answers.append(store.get(*call[1:]))
    return answers


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_diary(lines, key, timestamp):
    """lines: (time, key, value). The kept answer after reading each line."""
    answer, kept = "", []
    for time, saved_key, value in lines:
        if saved_key == key and time <= timestamp:
            answer = value
        kept.append(answer)
    return kept


def trace_by_key(saves, timestamp):
    """saves: (time, value) of one key. The times read, newest first, until one fits."""
    read = []
    for time, _ in reversed(saves):
        read.append(time)
        if time <= timestamp:
            break
    return read


def trace_search(saves, timestamp):
    """(low, mid, high, fits) before each move of TimeMap.get, then the final low."""
    steps, low, high = [], 0, len(saves)
    while low < high:
        mid = (low + high) // 2
        fits = saves[mid][0] <= timestamp
        steps.append((low, mid, high, fits))
        if fits:
            low = mid + 1
        else:
            high = mid
    return steps, low


def most_looks(n):
    """Most middle looks TimeMap.get can need on a list of n saves."""
    return n.bit_length()
