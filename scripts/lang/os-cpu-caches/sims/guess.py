"""A next-line guess that stops at page edges, on both orders."""
import sys
sys.dont_write_bytecode = True
from _toy import ACCOUNTS, LINE, PAGE, SLOT, Cache, account_order, hash_order, walk

a = walk(account_order(), Cache(guess=True))
h = walk(hash_order(), Cache(guess=True))
plain_a = walk(account_order(), Cache())
plain_h = walk(hash_order(), Cache())
pages = -(-ACCOUNTS * SLOT // PAGE)
assert a.waits == pages == 1954                     # in order: waits only at each new page
assert plain_a.waits == 125_000
assert h.waits > 0.99 * plain_h.waits               # a random walk gets no help
assert h.fetched > plain_h.fetched                  # and its guesses are wasted trips
print(f"account_waits_without={plain_a.waits} account_waits_with={a.waits}")
print(f"hash_waits_without={plain_h.waits} hash_waits_with={h.waits} hash_fetched_with={h.fetched}")

# The picture on the card: four lines walked in order. Only the first one is waited for.
c = Cache(guess=True)
log = [c.read(i * SLOT) for i in range(32)]
assert c.waits == 1 and log.count(False) == 1
print(f"first32_waits={c.waits}")
