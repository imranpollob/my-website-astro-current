"""A toy account store for a chain that forks. Every block has its own slot number and names its parent.
The store keeps (slot, value) versions per account, as the index in the Agave client does, and never
overwrites one. A reader follows its own block's parents; a rooted block can no longer be undone."""


class Store:
    def __init__(self):
        self.parent = {}    # slot -> parent slot (None for the first block)
        self.versions = {}  # account -> {slot: value}

    def add_block(self, slot, parent, writes):
        assert slot not in self.parent and (parent is None or parent in self.parent)
        self.parent[slot] = parent
        for acct, value in writes.items():
            self.versions.setdefault(acct, {})[slot] = value

    def path(self, slot):
        """The block and all its ancestors, newest first."""
        while slot is not None:
            yield slot
            slot = self.parent[slot]

    def read(self, acct, slot):
        """The newest version written on this block's own chain."""
        have = self.versions.get(acct, {})
        for s in self.path(slot):
            if s in have:
                return have[s]
        return 0

    def rows(self):
        return sum(len(v) for v in self.versions.values())

    def root(self, root):
        """Drop dead-branch versions, and every rooted version older than the newest rooted one.
        Returns the blocks that can still be read and built on: the root and its descendants."""
        rooted = set(self.path(root))
        alive = {s for s in self.parent if s in rooted or root in self.path(s)}
        for acct, have in self.versions.items():
            newest = max((s for s in have if s in rooted), default=None)
            for s in list(have):
                if s not in alive or (s in rooted and s != newest):
                    del have[s]
        return {s for s in alive if s not in rooted or s == root}
