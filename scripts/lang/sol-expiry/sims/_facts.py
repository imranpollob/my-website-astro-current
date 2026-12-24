"""Protocol constants the cards rest on, each with its fetched source (checked 2026-12-24)."""

# solana-sdk, clock/src/lib.rs at tag clock@v4.0.0: MAX_RECENT_BLOCKHASHES = 300 and
# MAX_PROCESSING_AGE = MAX_RECENT_BLOCKHASHES / 2.
MAX_RECENT_BLOCKHASHES = 300
MAX_PROCESSING_AGE = MAX_RECENT_BLOCKHASHES // 2

# SIMD-0525 "Reduce Slot Times", status Activated: the target slot time is 200 ms after the last step.
TARGET_SLOT_MS = 200

# The age window in seconds at the target slot time, counted in blocks. solana.com's
# "Confirmation & finality" page says "about 30 seconds at 200ms slots".
WINDOW_SECONDS = MAX_PROCESSING_AGE * TARGET_SLOT_MS // 1000
