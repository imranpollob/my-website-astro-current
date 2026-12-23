"""Made-up traffic for the example, shared by the estimate and batching sims."""
TPS = 20            # made up
RAW_BYTES = 300     # made up
SQUEEZE = 3         # made up compression ratio
SMALL = RAW_BYTES // SQUEEZE
PER_SECOND = TPS * SMALL
