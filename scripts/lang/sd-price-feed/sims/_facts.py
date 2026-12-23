"""Constants from fetched primary sources, and the toy feed rules shared by the sims.
Prices are whole cents, so every sum is exact."""

# https://docs.cdp.coinbase.com/exchange/websocket-feed/channels
COINBASE_HEARTBEAT_S = 1          # "heartbeat messages for specific products every second"
COINBASE_BATCH_MS = 5000          # ticker_batch: "latest price updates every 5000 milliseconds"
# https://blog.synthetix.io/response-to-oracle-incident/  (25 Jun 2019)
SYNTHETIX_FACTOR = 1000           # "a price 1000x higher than the current rate for Korean Won"
SYNTHETIX_LIVE = 2                # "only being served by two API's at that time"

# ---- choices of our toy design (not facts about any company) ----
MIN_SOURCES = 3                   # fewer fresh sources: publish nothing new, mark the feed stale
TIMEOUT_S = 3                     # a source that sends nothing for this long drops out
OUTLIER_PCT = 1                   # the volume weighted version drops prices this far from the median
THRESHOLD_BP = 10                 # publish on a move above 0.10 percent ...
HEARTBEAT_S = 10                  # ... or after this long without publishing
COINS, VENUES, PER_SECOND, CLIENTS, WATCH = 200, 5, 10, 10_000, 5   # made up
VOLUMES = {"A": 30, "B": 20, "C": 10, "D": 30, "E": 10}   # toy trading volumes


# ---- toy values drawn on figures ----
CALM = {"A": 9998, "B": 10003, "C": 10000, "D": 10001, "E": 9999}    # an ordinary moment
BEFORE_CENTS = 10000                    # every source, and the last price sent, before the bad second
FANOUT_SKIPPED = (10005, 10011)         # prices a slow client never receives
FANOUT_TIME = "10:00:05"
SHAPE_DATE = "2026-01-01T10:00:00Z"     # one instant, written as a date ...
SHAPE_MS = 1767261600000                # ... and as milliseconds since 1970


def mean(prices):
    return sum(prices) / len(prices)


def median(prices):
    s = sorted(prices)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def vwap(quotes):
    """quotes: list of (price, volume)."""
    return sum(p * v for p, v in quotes) / sum(v for _, v in quotes)


def near(quotes, pct=OUTLIER_PCT):
    """The quotes within pct percent of the median price."""
    m = median([p for p, _ in quotes])
    return [(p, v) for p, v in quotes if abs(p - m) * 100 <= pct * m]


def money(cents):
    return f"{cents / 100:.2f}"
