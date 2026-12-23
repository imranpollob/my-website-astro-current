"""A toy descriptor table. open(2): a new descriptor is the lowest number not in use.
getrlimit(2): going past the limit fails with EMFILE, "Too many open files"."""

# The tiny table the cards draw. Real limits are far bigger; this is a toy.
LIMIT = 32
STD = 3        # standard input, output and error
LISTEN = 2     # one listening socket for peers, one for wallet calls
DB_FILES = 8
PEERS = 6


class TooManyOpenFiles(Exception):
    pass


class Table:
    def __init__(self, limit=LIMIT):
        self.limit = limit
        self.slots = {}

    def open(self, kind):
        for n in range(self.limit):
            if n not in self.slots:
                self.slots[n] = kind
                return n
        raise TooManyOpenFiles("Too many open files")

    def close(self, n):
        del self.slots[n]

    def count(self, kind=None):
        return len([k for k in self.slots.values() if kind is None or k == kind])


def node(limit=LIMIT):
    """N1 just after start: standard streams, listeners, database files and peers."""
    t = Table(limit)
    for kind, n in (("std", STD), ("listen", LISTEN), ("db", DB_FILES), ("peer", PEERS)):
        for _ in range(n):
            t.open(kind)
    return t
