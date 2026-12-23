"""A toy LSM tree with compaction. A labelled toy, not a database.

Sizes are counted in entries, and every entry is the same size. An entry is key -> (sequence number,
value). A delete is the value TOMB. Level 0 holds whole flushed memtables, whose key ranges overlap.
Levels 1 and below each hold files that do not overlap, so a read checks at most one file there.
"Entries written" counts every entry that goes to disk: the log, the flushes and the merges.
"""
from bisect import bisect_left, bisect_right

TOMB = "deleted"


def merge(files, drop_tombstones=False):
    """Merge files given oldest first into one sorted list. The newest entry of each key wins."""
    out = {}
    for f in files:
        out.update(f)
    return sorted((k, v) for k, v in out.items() if not (drop_tombstones and v == TOMB))


class File:
    def __init__(self, items):
        self.data = dict(items)
        self.lo, self.hi = min(self.data), max(self.data)

    def __len__(self):
        return len(self.data)

    def overlaps(self, lo, hi):
        return self.lo <= hi and lo <= self.hi


class Job:
    """One merge: the input files, and the files that will replace them."""

    def __init__(self, level, inputs, below, outputs):
        self.level, self.inputs, self.below, self.outputs = level, inputs, below, outputs
        self.cost = sum(len(f) for f in outputs)


class Leveled:
    """Level 1 holds base entries, and each level under it holds ten times the one above."""

    def __init__(self, memtable=500, base=2000, fanout=10, l0_trigger=4, file_size=500, depth=5):
        self.memtable, self.base, self.fanout = memtable, base, fanout
        self.l0_trigger, self.file_size = l0_trigger, file_size
        self.mem = {}
        self.l0 = []  # oldest first
        self.levels = [[] for _ in range(depth)]  # levels[0] is level 1, each sorted by key
        self.cursor = [None] * depth
        self.app = self.log = self.flushed = self.merged = 0
        self.moves = {}  # level -> [entries moved down, entries written by those merges]

    # writing
    def put(self, key, value, flush=True):
        self.app += 1
        self.log += 1
        self.mem[key] = value
        if flush and len(self.mem) >= self.memtable:
            self.flush()

    def flush(self):
        self.l0.append(File(self.mem.items()))
        self.flushed += len(self.mem)
        self.mem = {}

    def written(self):
        return self.log + self.flushed + self.merged

    def amplification(self):
        return self.written() / self.app

    # reading
    def get(self, key):
        """(value or None, files checked). Newest first, stop at the first hit."""
        if key in self.mem:
            v = self.mem[key]
            return (None if v == TOMB else v), 0
        checked = 0
        for f in reversed(self.l0):
            if f.lo <= key <= f.hi:
                checked += 1
                if key in f.data:
                    v = f.data[key]
                    return (None if v == TOMB else v), checked
        for level in self.levels:
            i = bisect_right([f.lo for f in level], key) - 1
            if i >= 0 and key <= level[i].hi:
                checked += 1
                if key in level[i].data:
                    v = level[i].data[key]
                    return (None if v == TOMB else v), checked
        return None, checked

    # compaction
    def size(self, n):
        return sum(len(f) for f in self.levels[n])

    def target(self, n):
        return self.base * self.fanout ** n

    def disk_entries(self):
        return sum(len(f) for f in self.l0) + sum(self.size(n) for n in range(len(self.levels)))

    def pick(self):
        """The most overfull level first, as a score: files over the trigger, or size over target."""
        scores = [(len(self.l0) / self.l0_trigger, 0)]
        scores += [(self.size(n) / self.target(n), n + 1) for n in range(len(self.levels) - 1)]
        score, level = max(scores, key=lambda s: (s[0], -s[1]))
        if (level == 0 and len(self.l0) < self.l0_trigger) or (level > 0 and score <= 1):
            return None
        if level == 0:
            inputs = list(self.l0)
        else:
            files = self.levels[level - 1]
            after = self.cursor[level - 1]
            i = 0 if after is None else bisect_right([f.lo for f in files], after) % len(files)
            inputs = [files[i]]
            self.cursor[level - 1] = files[i].lo
        lo, hi = min(f.lo for f in inputs), max(f.hi for f in inputs)
        below = [f for f in self.levels[level] if f.overlaps(lo, hi)]
        lo = min([lo] + [f.lo for f in below])
        hi = max([hi] + [f.hi for f in below])
        nothing_older = not any(f.overlaps(lo, hi) for n in range(level + 1, len(self.levels)) for f in self.levels[n])
        # Oldest first: the level below is older than what comes down onto it.
        items = merge([f.data for f in below] + [f.data for f in inputs], drop_tombstones=nothing_older)
        outputs = [File(items[i:i + self.file_size]) for i in range(0, len(items), self.file_size)]
        return Job(level, inputs, below, outputs)

    def finish(self, job):
        src = self.l0 if job.level == 0 else self.levels[job.level - 1]
        for f in job.inputs:
            src.remove(f)
        dst = self.levels[job.level]
        for f in job.below:
            dst.remove(f)
        dst.extend(job.outputs)
        dst.sort(key=lambda f: f.lo)
        self.merged += job.cost
        if job.level > 0:
            m = self.moves.setdefault(job.level, [0, 0])
            m[0] += sum(len(f) for f in job.inputs)
            m[1] += job.cost

    def compact(self):
        """Run every merge that is due. Returns the most entries on disk at once while doing it."""
        peak = self.disk_entries()
        while (job := self.pick()) is not None:
            peak = max(peak, self.disk_entries() + job.cost)  # old and new files both exist
            self.finish(job)
        return peak


class Tiered:
    """Each tier collects runs of about one size. A full tier is merged into one run in the next."""

    def __init__(self, memtable=500, width=4):
        self.memtable, self.width = memtable, width
        self.mem = {}
        self.tiers = [[]]  # tiers[0] is the newest, each a list of runs, oldest first
        self.app = self.log = self.flushed = self.merged = 0
        self.peak = 0

    def put(self, key, value):
        self.app += 1
        self.log += 1
        self.mem[key] = value
        if len(self.mem) >= self.memtable:
            self.tiers[0].append(File(self.mem.items()))
            self.flushed += len(self.mem)
            self.mem = {}
            self.compact()

    def disk_entries(self):
        return sum(len(f) for t in self.tiers for f in t)

    def compact(self):
        n = 0
        while n < len(self.tiers):
            if len(self.tiers[n]) >= self.width:
                runs = self.tiers[n]
                if n + 1 == len(self.tiers):
                    self.tiers.append([])
                bottom = all(not t for t in self.tiers[n + 1:])
                run = File(merge([r.data for r in runs], drop_tombstones=bottom))
                self.peak = max(self.peak, self.disk_entries() + len(run))
                self.tiers[n + 1].append(run)
                self.tiers[n] = []
                self.merged += len(run)
            n += 1
        self.peak = max(self.peak, self.disk_entries())

    def written(self):
        return self.log + self.flushed + self.merged

    def amplification(self):
        return self.written() / self.app

    def get(self, key):
        if key in self.mem:
            v = self.mem[key]
            return (None if v == TOMB else v), 0
        checked = 0
        for tier in self.tiers:
            for f in reversed(tier):
                if f.lo <= key <= f.hi:
                    checked += 1
                    if key in f.data:
                        v = f.data[key]
                        return (None if v == TOMB else v), checked
        return None, checked

    def runs(self):
        return sum(len(t) for t in self.tiers)
