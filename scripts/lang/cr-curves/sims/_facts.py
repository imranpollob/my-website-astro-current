"""Sourced constants. Nothing here is computed; each line names the fetched page it comes from."""

# https://eips.ethereum.org/EIPS/eip-7951 (status Final)
P256VERIFY_ADDRESS = 0x100
P256VERIFY_GAS = 6900
P256VERIFY_INPUT_BYTES = 160  # hash, r, s, x, y: 32 bytes each
# same page, Gas Cost Justification: the price of ecrecover
ECRECOVER_GAS = 3000
# https://eips.ethereum.org/EIPS/eip-7607 (Meta EIP, Fusaka): includes EIP-7951; mainnet activation
FUSAKA_MAINNET = "2025-12-03"
# https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7212.md (the earlier rollup version)
RIP7212_GAS = 3450

# Elliptic curves for signing that each product's own documentation lists, at the time of writing (2026-12-23).
# Apple: developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave
#        "Works only with NIST P-256 elliptic curve keys."
# Android: developer.android.com/privacy-and-security/keystore
#        StrongBox's subset of algorithms lists "ECDSA, ECDH P-256" and no other elliptic curve.
# AWS KMS: docs.aws.amazon.com/kms/latest/developerguide/symm-asymm-choose-key-spec.html
#        ECC_NIST_P256, ECC_SECG_P256K1 ("commonly used for cryptocurrency"), ECC_NIST_EDWARDS25519.
CURVES = ("P-256", "secp256k1", "Ed25519")
SUPPORT = (
    ("Apple Secure Enclave", ("P-256",)),
    ("Android StrongBox", ("P-256",)),
    ("AWS KMS", ("P-256", "secp256k1", "Ed25519")),
)

# The field primes and curve equations as the cards write them. kat.py checks each against SEC 2 and SP 800-186.
SECP256K1_P = 2**256 - 2**32 - 977
SECP256K1_B = 7
ED25519_P = 2**255 - 19
