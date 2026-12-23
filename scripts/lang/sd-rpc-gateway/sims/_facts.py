"""Real constants the cards state, each with the source it was read from (fetched 2026-12-22)."""

# https://ethereum.org/developers/docs/consensus-mechanisms/pos/ : "slots (12 seconds) and epochs (32 slots)"
SLOT_SECONDS = 12
EPOCH_SLOTS = 32
# https://ethereum.org/developers/docs/nodes-and-clients/archive-nodes/ :
# a full node "only caches the past few states, e.g., the state associated with the last 128 blocks"
FULL_NODE_STATES = 128
# same page: Erigon, Reth and path-based Geth "roughly 2-3TB", Besu and Nethermind "12TB or more"
ARCHIVE_TB = ("2 to 3 TB", "12 TB or more")
# https://www.alchemy.com/docs/reference/compute-unit-costs
UNITS = {"eth_blockNumber": 10, "eth_getBalance": 20, "eth_call": 26, "eth_getLogs": 60}
# https://www.alchemy.com/docs/reference/throughput :
# "a Free tier customer with a 300 CU/s limit can consume up to 3,000 CUs over any 10-second period"
FREE_UNITS_PER_SECOND = 300
WINDOW_SECONDS = 10
