"""Constants for the sd-reliability short, each from a primary source fetched 2026-12-22.

Everything else in the sims is a toy value made up for the example, and the cards say so.
"""
from fractions import Fraction as F

# https://sre.google/sre-book/availability-table/  (allowed unavailability per month, minutes)
SRE_TABLE_MIN_PER_MONTH = {"99": F("7.2") * 60, "99.9": F("43.2"), "99.99": F("4.32")}
DAYS = 30

# https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/availability.html
AWS_THREE_AT_FOUR_NINES = "99.97"        # 99.99% x 99.99% x 99.99%
AWS_TWO_AT_THREE_NINES = "99.9999"       # 100% - 0.1% x 0.1%, for independent components

# https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones
AWS_ZONES = 3
AWS_ZONE_LOAD_PERCENT = 66               # "only 66 percent of the level for which we have load-tested it"

# https://sre.google/sre-book/addressing-cascading-failures/  (3 layers, 4 attempts each: 64)
SRE_LAYERS, SRE_ATTEMPTS, SRE_PRODUCT = 3, 4, 64

# https://sre.google/sre-book/handling-overload/  (per-request and per-client retry budgets)
SRE_TRIES_PER_REQUEST = 3
SRE_RETRY_RATIO = F(1, 10)

# https://martinfowler.com/bliki/CircuitBreaker.html  (example failure threshold)
FOWLER_THRESHOLD = 5
