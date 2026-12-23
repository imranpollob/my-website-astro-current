"""Shared numbers for the sd-estimates short. Every figure and card number comes from here.

Made-up inputs (the example, not the world) are marked MADE UP. Real inputs come from fetched sources:
  latency_numbers.txt  Jeff Dean's latency numbers as kept by Peter Norvig and others, gist
                       https://gist.githubusercontent.com/jboner/2841832/raw (about 2012, so "roughly")
  machine              the example machine and disk in the Google SRE Workbook, chapter 12
                       (https://sre.google/workbook/non-abstract-design/): 64 GB RAM, 1 Gbps network,
                       a common 4 TB disk that might sustain 200 operations a second.
"""
import hashlib
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GIST_SHA = "e0cef40a27dc4eef0fa906e96474532705067894b4ad5c4f9ee5d0ca8b1c0163"

# ---------- the example (MADE UP) ----------
USERS = 10_000_000
ACTIONS = 20                 # actions per user per day
PEAK_FACTOR = 3              # busiest hour is three times the average (made-up assumption)
PAY_PER_USER = 1             # one action in twenty is a payment that writes one row
ROW_BYTES = 200
REPLY_BYTES = 2_000
BIG_REPLY_BYTES = 100_000    # the unit-slip example
DAY_S = 24 * 60 * 60
ROUND_DAY_S = 100_000        # the powers-of-ten shortcut

# ---------- the example machine (SRE Workbook, chapter 12) ----------
RAM_GB = 64
NET_GBPS = 1
DISK_TB = 4
DISK_IOPS = 200

# ---------- traffic ----------
PER_DAY = USERS * ACTIONS
AVG = PER_DAY / DAY_S
PEAK = AVG * PEAK_FACTOR
ROUND_AVG = PER_DAY / ROUND_DAY_S
ROUND_PEAK = ROUND_AVG * PEAK_FACTOR
WRITES_DAY = USERS * PAY_PER_USER
WRITE_AVG = WRITES_DAY / DAY_S
WRITE_PEAK = WRITE_AVG * PEAK_FACTOR

# a toy day: hourly multipliers of the average rate, mean exactly one, busiest hour exactly three
HOURS = [0.3] * 6 + [0.6, 0.9, 1.2, 1.2, 1.2, 1.5, 3.0, 2.2, 1.2, 1.0, 1.0, 1.2, 1.5, 1.5, 1.2, 0.9, 0.6, 0.3]


def backlog(capacity):
    """Hours of work waiting at the end of each hour when the service does `capacity` x the average rate."""
    q, out = 0.0, []
    for h in HOURS:
        q = max(0.0, q + h - capacity)
        out.append(round(q, 6))
    return out


# ---------- storage ----------
ROWS_YEAR = WRITES_DAY * 365
DAY_BYTES = WRITES_DAY * ROW_BYTES
YEAR_BYTES = DAY_BYTES * 365
YEAR_GB = YEAR_BYTES / 1e9
FIVE_TB = YEAR_BYTES * 5 / 1e12

# ---------- one machine ----------
PEAK_MBS = PEAK * REPLY_BYTES / 1e6           # megabytes a second
PEAK_MBITS = PEAK_MBS * 8                      # megabits a second
NET_PCT = PEAK_MBITS / (NET_GBPS * 1000) * 100
READ_DISKS = math.ceil(PEAK / DISK_IOPS)
WRITE_DISKS = math.ceil(WRITE_PEAK / DISK_IOPS)
RAM_MACHINES = math.ceil(YEAR_GB / RAM_GB)
BIG_MBS = PEAK * BIG_REPLY_BYTES / 1e6
BIG_GBITS = BIG_MBS * 8 / 1000
NET_MBS = NET_GBPS * 1000 / 8                  # what one gigabit a second is in megabytes a second


# ---------- latency ladder, parsed from the saved gist ----------
def ladder_lines():
    raw = open(os.path.join(HERE, "latency_numbers.txt"), "rb").read()
    assert hashlib.sha256(raw).hexdigest() == GIST_SHA
    return raw.decode().split("\n")


def ns(name):
    for l in ladder_lines():
        m = re.match(r"^(.+?)\s{2,}([\d,\.]+)\s+ns\b", l)
        if m and m.group(1).strip() == name:
            return float(m.group(2).replace(",", ""))
    raise KeyError(name)


L1 = ns("L1 cache reference")
MEM = ns("Main memory reference")
SSD = ns("Read 4K randomly from SSD*")
DC = ns("Round trip within same datacenter")
OCEAN = ns("Send packet CA->Netherlands->CA")
RUNGS = [("L1 cache", L1), ("Memory", MEM), ("SSD read", SSD), ("Same-datacenter round trip", DC), ("Ocean round trip", OCEAN)]
SCALED = [(n, v / MEM) for n, v in RUNGS]      # a memory read as one second

# ---------- the walk: Alice taps Pay ----------
CALLS = 3
WALK_STEPS = [("Phone to the datacenter and back", OCEAN / 1e6)] + [(f"Database call {i + 1}", (DC + SSD) / 1e6) for i in range(CALLS)]
WALK_MS = sum(v for _, v in WALK_STEPS)
WALK_CACHED_MS = OCEAN / 1e6 + CALLS * (DC + MEM) / 1e6
OCEAN_SHARE = OCEAN / 1e6 / WALK_MS * 100

# ---------- how the answer moves with an assumption ----------
SENS = [(a, USERS * a / DAY_S) for a in (10, 20, 40)]
