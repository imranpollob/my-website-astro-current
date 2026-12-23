"""Real constants the cards state, each with the source it was read from (fetched 2026-12-22)."""

# https://eips.ethereum.org/EIPS/eip-4844 : FIELD_ELEMENTS_PER_BLOB = 4096, 32 bytes each,
# and blob gas is charged as GAS_PER_BLOB * number of blobs, so a blob is paid for whole
BLOB_BYTES = 4096 * 32
# https://ethereum.org/developers/docs/consensus-mechanisms/pos/ : slots of 12 seconds
SLOT_SECONDS = 12
# https://docs.optimism.io/op-stack/transactions/transaction-finality : soft "about two seconds"
# on OP Mainnet, data in an Ethereum block "a few minutes", finalized "about 15 to 30 minutes";
# services acting off chain "should wait for at least the safe stage"
OP_FINAL_MINUTES = (15, 30)
OP_SOFT_SECONDS = 2
# https://docs.optimism.io/op-stack/protocol/outages : sequencer window "12 hours by default"
OP_WINDOW_HOURS = 12
# https://docs.arbitrum.io/how-arbitrum-works/deep-dives/forced-transactions :
# delayBlocks is 7200 Ethereum blocks on Arbitrum One, the longest force-inclusion window
ARB_DELAY_BLOCKS = 7200
ARB_MAX_HOURS = ARB_DELAY_BLOCKS * SLOT_SECONDS // 3600
assert ARB_MAX_HOURS == 24
