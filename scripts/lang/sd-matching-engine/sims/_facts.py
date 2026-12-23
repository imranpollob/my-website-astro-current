"""Constants the sims and figures use, each with its fetched source (read 2026-12-23).

latency_numbers.txt  Jeff Dean's latency numbers as kept by Peter Norvig and others,
  https://gist.githubusercontent.com/jboner/2841832/raw  (the figures date from about 2012; say "roughly")
"""
import hashlib
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GIST_SHA = "e0cef40a27dc4eef0fa906e96474532705067894b4ad5c4f9ee5d0ca8b1c0163"
# martinfowler.com/articles/lmax.html (12 July 2011): "6 million orders per second on a single thread"
LMAX_PER_SECOND = 6_000_000
LMAX_YEAR = 2011


def datacenter_round_trip_ns():
    raw = open(os.path.join(HERE, "latency_numbers.txt"), "rb").read()
    assert hashlib.sha256(raw).hexdigest() == GIST_SHA
    for line in raw.decode().split("\n"):
        m = re.match(r"^(.+?)\s{2,}([\d,\.]+)\s+ns\b", line)
        if m and m.group(1).strip() == "Round trip within same datacenter":
            return int(float(m.group(2).replace(",", "")))
    raise KeyError("round trip")


# ---- numbers made up for the example ----
PEAK_PER_MARKET = 10_000      # orders and cancels per second, busiest market
RESTING = 1_000_000           # orders waiting in that book
BYTES = 200                   # bytes per order record
AVERAGE_ALL = 2_000           # messages per second, whole exchange, on average
ROUND_TRIPS = 2               # database trips while the market is locked: read, then write

# ---- the walk: six resting orders, then Alice ----
RESTING_ORDERS = [
    (1, "sell", 102, 3, "Bob"), (2, "sell", 101, 2, "seller"), (3, "sell", 101, 1, "seller"),
    (4, "sell", 103, 5, "seller"), (5, "buy", 100, 4, "buyer"), (6, "buy", 99, 2, "buyer"),
]
ALICE = (7, "buy", 102, 8, "Alice")
