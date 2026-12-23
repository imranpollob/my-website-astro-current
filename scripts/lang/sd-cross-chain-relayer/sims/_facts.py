"""Constants from fetched sources (checked 2026-12-23), and the made-up numbers of the example."""
# https://ethereum.org/developers/docs/consensus-mechanisms/pos/ : slots of 12 seconds, epochs of 32 slots
SLOT_SECONDS = 12
EPOCH_SLOTS = 32
# https://docs.chain.link/ccip/concepts/execution-latency/ftf : Ethereum finality takes 2 epochs,
# about 12.8 to 19 minutes
FINALITY_EPOCHS = 2
# https://wormhole.com/docs/protocol/infrastructure/guardians/ : 19 Guardians, 13 signatures
GUARDIANS = 19
QUORUM = 13

# made up for the example
MESSAGES_PER_DAY = 100_000
GAS_TANK_DELIVERIES = 500
VAULT = 10_000          # coins the far contract could mint against
BUCKET = 500            # coins
REFILL_PER_HOUR = 100   # coins
PAUSE_AFTER_HOURS = 2
TOY_MESSAGES = 10_000
TOY_WAITS = (1, 3)      # confirmations the toy relayer tries, besides finality
TAMPERED_AMOUNT = 50    # what a changed message asks for
TOY_UNFINAL = 8         # in the toy chain, a block is final once 8 blocks sit on it, so reorgs stay shallower
