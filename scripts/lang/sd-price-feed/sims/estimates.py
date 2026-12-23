"""Made-up sizes for the example."""
from _facts import CLIENTS, COINS, PER_SECOND, VENUES, WATCH

streams = COINS * VENUES
ingest = streams * PER_SECOND
per_coin = VENUES * PER_SECOND                  # if every incoming update makes a new price
per_client = per_coin * WATCH
out = per_client * CLIENTS
assert (streams, ingest, per_coin, per_client, out) == (1000, 10_000, 50, 250, 2_500_000)
print(f"coins {COINS}")
print(f"venues {VENUES}")
print(f"per source per second {PER_SECOND}")
print(f"streams {streams}")
print(f"ingest per second {ingest}")
print(f"clients {CLIENTS}")
print(f"watching {WATCH}")
print(f"out per second {out}")
