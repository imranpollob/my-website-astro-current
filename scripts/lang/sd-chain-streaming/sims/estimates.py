"""Back of envelope numbers for the stream. All inputs are made up (see _facts.py)."""
import math

from _facts import (BYTES_PER_UPDATE, CLIENTS, MATCHES_PER_CLIENT_PER_SECOND, PROVIDER_REPLAY_HOURS,
                    UPDATES_PER_SECOND)

bytes_in = UPDATES_PER_SECOND * BYTES_PER_UPDATE
everything_out = bytes_in * CLIENTS
messages_out = CLIENTS * MATCHES_PER_CLIENT_PER_SECOND
filtered_out = messages_out * BYTES_PER_UPDATE
polls = CLIENTS                                   # each app asks once a second
ONE_SERVER = 30_000                               # messages a second, made up
servers = math.ceil(messages_out / ONE_SERVER)
log_per_hour = bytes_in * 3600
log_provider_window = log_per_hour * PROVIDER_REPLAY_HOURS
BIG_BUFFER = 1_000
big_buffers = CLIENTS * BIG_BUFFER * BYTES_PER_UPDATE

assert bytes_in == 2_500_000                      # "two and a half megabytes a second"
assert everything_out == 25_000_000_000           # "twenty five gigabytes a second"
assert messages_out == 100_000                    # "a hundred thousand messages a second"
assert filtered_out == 50_000_000                 # "fifty megabytes"
assert everything_out // filtered_out == 500      # "five hundred times less"
assert servers == 4 and CLIENTS // servers == 2_500
assert log_per_hour == 9_000_000_000              # "nine gigabytes an hour"
assert big_buffers == 5_000_000_000               # "five gigabytes"

print(f"bytes in per second {bytes_in}")
print(f"everything out per second {everything_out}")
print(f"messages out per second {messages_out}")
print(f"filtered out per second {filtered_out}")
print(f"polls per second {polls}")
print(f"one server messages per second {ONE_SERVER}")
print(f"servers needed {servers}")
print(f"log bytes per hour {log_per_hour}")
print(f"log bytes provider window {log_provider_window}")
print(f"big buffer {BIG_BUFFER} total bytes {big_buffers}")
