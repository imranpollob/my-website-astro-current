"""How much work and space the votes of one slot take, one by one and aggregated.

VALIDATORS is the example size in eth2book ("With 500,000 active validators").
SLOTS_PER_EPOCH = 32 (consensus-specs phase0), 12 s per slot (configs/mainnet.yaml).
VERIFY_US is the BLS verify time on a typical laptop, ECDSA_US the ECDSA one
(draft-irtf-cfrg-bls-signature-07, section 1.1). Signature 96 bytes (BLSSignature).
TARGET_AGGREGATORS = 16 is TARGET_AGGREGATORS_PER_COMMITTEE (consensus-specs phase0/validator.md).
Pairings (draft, CoreVerify and CoreAggregateVerify): one signature or one aggregate on a shared
message takes 2; an aggregate over n different messages takes n + 1.
"""
VALIDATORS, SLOTS_PER_EPOCH, SLOT_S = 500_000, 32, 12
VERIFY_US, ECDSA_US, SIG_BYTES = 2700, 79, 96

votes = VALIDATORS // SLOTS_PER_EPOCH  # every validator attests once per epoch
per_second = votes / SLOT_S
assert votes == 15625 and per_second > 1300  # eth2book: "over 1,300 attestations per second"
seconds = votes * VERIFY_US / 1e6
assert 40 < seconds < 45 and seconds > SLOT_S
ratio = VERIFY_US / ECDSA_US
assert 30 < ratio < 40
print(f"votes {votes} per-second {per_second:.0f} one-by-one-seconds {seconds:.0f} slot {SLOT_S}")
print(f"ratio-vs-ecdsa {ratio:.0f}")
print(f"example-validators {VALIDATORS}")
print(f"verify-ms bls {VERIFY_US / 1000:.1f} ecdsa {ECDSA_US / 1000:.2f}")
TARGET_AGGREGATORS, DISTINCT = 16, 3
print(f"aggregators-per-committee {TARGET_AGGREGATORS}")
print(f"agg-pairings same-message 2 distinct-messages {DISTINCT} pairings {DISTINCT + 1}")

# best case: every validator of the slot signs the same vote
bits = (votes + 7) // 8
separate, merged = votes * SIG_BYTES, SIG_BYTES + bits
assert separate == 1_500_000 and bits == 1954 and merged == 2050
print(f"bytes separate {separate} bits {bits} merged {merged}")
print(f"pairings separate {2 * votes} merged 2")
