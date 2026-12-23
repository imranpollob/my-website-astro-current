"""Constants and made-up inputs shared by the sims. Sources fetched 2026-12-22."""

# Made-up numbers for the example.
CLIENTS = 10_000
UPDATES_PER_SECOND = 5_000
BYTES_PER_UPDATE = 500
MATCHES_PER_CLIENT_PER_SECOND = 10
BUFFER_LIMIT = 50               # updates one client may have waiting
SERVER_READS_AT = [4_811, 4_813, 4_812, 4_810]   # picture only: each server's own place in the log

# https://www.helius.dev/docs/laserstream/historical-replay :
# "You can replay up to ~48 hours of history" (a named example, at the time of writing)
PROVIDER_REPLAY_HOURS = 48
