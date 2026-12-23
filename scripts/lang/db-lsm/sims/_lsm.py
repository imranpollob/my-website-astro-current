"""A toy log structured merge tree. A labelled toy, not a database.

Memory holds the memtable (lost on a power cut). Disk holds the log and the sorted files, which are
never changed after they are written. Files are kept oldest first. A delete is a write of TOMB.
"""
TOMB = "deleted"


class LSM:
    def __init__(self, capacity):
        self.capacity = capacity
        self.mem = {}
        self.log = []
        self.files = []

    def put(self, key, value):
        self.log.append((key, value))
        self.mem[key] = value
        if len(self.mem) >= self.capacity:
            self.flush()

    def delete(self, key):
        self.put(key, TOMB)

    def flush(self):
        """One sorted file, one pass. Tombstones go into the file too. Then the log can go."""
        if self.mem:
            self.files.append(tuple(sorted(self.mem.items())))
        self.mem, self.log = {}, []

    def get(self, key):
        """Newest first, stop at the first hit. Returns (value or None, files checked, where)."""
        if key in self.mem:
            v = self.mem[key]
            return (None if v == TOMB else v), 0, "memtable"
        for n, f in enumerate(reversed(self.files), 1):
            d = dict(f)
            if key in d:
                number = len(self.files) - n + 1
                return (None if d[key] == TOMB else d[key]), n, f"file {number}"
        return None, len(self.files), "nowhere"

    def power_cut(self):
        """Memory is lost, then rebuilt by replaying the log in order."""
        self.mem = {}
        for k, v in self.log:
            self.mem[k] = v


def merge(files, drop_tombstones):
    """Merge files given oldest first into one. The newest entry of each key wins."""
    out = {}
    for f in files:
        out.update(f)
    if drop_tombstones:
        out = {k: v for k, v in out.items() if v != TOMB}
    return tuple(sorted(out.items()))
