"""Constants the sims and figures use, each with its fetched source (read 2026-12-23)."""
# ethereum.org/developers/docs/blocks/ : slots are spaced twelve seconds apart
SLOT_SECONDS = 12
# geth core/txpool/legacypool/legacypool.go : DefaultConfig.PriceBump = 10 (percent);
# list.go : a replacement needs BOTH fee cap and tip at or above old * (100 + bump) / 100, and above old
GETH_PRICE_BUMP = 10
# bitcoinops.org/en/payment-batching/ : virtual bytes of one input, one output, other overhead
INPUT_VBYTES = 67
OUTPUT_VBYTES = 31
OVERHEAD_VBYTES = 11
# help.crypto.com (24h withdrawal lock on a newly added address); support.kraken.com (hold after a password change)
ADDRESS_LOCK_HOURS = 24
