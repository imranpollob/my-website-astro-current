"""Shared toy model for the os-cpu-caches short: cache lines, a small LRU cache, and the accounts.

Account number i sits at position i of an array of 8-byte balances. "Hash order" visits the
accounts sorted by keccak256(address), the path Ethereum's state trie uses for an account.
"""
from collections import OrderedDict
from functools import lru_cache

from Crypto.Hash import keccak

LINE = 64                 # bytes in a cache line
SLOT = 8                  # bytes in one balance of the toy
PER_LINE = LINE // SLOT
ACCOUNTS = 1_000_000
CACHE_LINES = 512         # a 32 KB cache, the size of the measured machine's first level
PAGE = 4096
RECORD = 64               # one toy account record: the balance and other fields


class Cache:
    """Fully associative, least recently used cache of whole lines.

    With guess=True a miss, or the first use of a guessed line, also fetches the next line,
    unless it starts a new page.
    """

    def __init__(self, lines=CACHE_LINES, guess=False):
        self.lines, self.guess = lines, guess
        self.held = OrderedDict()   # line number -> True while it is an unused guess
        self.waits = self.fetched = 0

    def _put(self, n, guessed):
        self.held[n] = guessed
        self.fetched += 1
        if len(self.held) > self.lines:
            self.held.popitem(last=False)

    def read(self, address):
        n = address // LINE
        if n in self.held:
            first_use = self.held[n]
            self.held[n] = False
            self.held.move_to_end(n)
            hit = True
        else:
            self.waits += 1
            self._put(n, False)
            first_use, hit = False, False
        if self.guess and (not hit or first_use):
            after = n + 1
            if after % (PAGE // LINE) and after not in self.held:
                self._put(after, True)
        return hit


def address_of(account):
    return account.to_bytes(20, "big")


@lru_cache(maxsize=None)
def hash_order(n=ACCOUNTS):
    def key(i):
        return keccak.new(digest_bits=256, data=address_of(i)).digest()
    return tuple(sorted(range(n), key=key))


def account_order(n=ACCOUNTS):
    return range(n)


def walk(order, cache, stride=SLOT):
    for i in order:
        cache.read(i * stride)
    return cache
