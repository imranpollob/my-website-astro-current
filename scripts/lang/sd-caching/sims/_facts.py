"""Constants for the sd-caching short.

TOY numbers are made up for the example (the card says so). PAPER numbers come from a fetched source:
Nishtala and others, "Scaling Memcache at Facebook" (NSDI 2013), section 3.2.1 on leases:
a lease token is returned once every 10 seconds per key by default, and for a set of herd-prone keys
watched for one week the peak database query rate was 17K/s without leases and 1.3K/s with them.
"""
CACHE_MS = 1          # toy: time to answer from the cache
SOURCE_MS = 50        # toy: time to answer from the database
HIT_RATES = [50, 80, 90, 95, 99]
PAPER_PEAK_WITHOUT = 17000   # queries a second, from the paper
PAPER_PEAK_WITH = 1300       # queries a second, from the paper
PAPER_LEASE_SECONDS = 10     # one token per key per this many seconds, by default
