"""Real BLS12-381 signatures with py_ecc, using Ethereum's ciphersuite (min-pubkey-size, PoP).

vectors/*.json are unchanged files from ethereum/bls12-381-tests v0.1.2 (bls_tests_json.tar.gz):
sign/sign_case_11b8c7cad5238946, aggregate/aggregate_0xabab...abab,
fast_aggregate_verify/..._valid_3d7576f3c0e3570a and ..._extra_pubkey_4f079f946446fabf.
"""
import json
import random
from pathlib import Path

from py_ecc.bls import G2ProofOfPossession as bls


def vec(name):
    return json.loads((Path("vectors") / name).read_text())


def b(h):
    return bytes.fromhex(h[2:])


# the ciphersuite named in the consensus spec (phase0 beacon-chain.md, "BLS signatures")
assert bls.DST == b"BLS_SIG_BLS12381G2_XMD:SHA-256_SSWU_RO_POP_"

# official known-answer vectors
v = vec("sign.json")
assert bls.Sign(int(v["input"]["privkey"], 16), b(v["input"]["message"])) == b(v["output"])
v = vec("aggregate.json")
assert bls.Aggregate([b(s) for s in v["input"]]) == b(v["output"])
for name in ("fast_valid.json", "fast_extra.json"):
    v = vec(name)
    i = v["input"]
    assert bls.FastAggregateVerify([b(p) for p in i["pubkeys"]], b(i["message"]), b(i["signature"])) is v["output"]
print("vectors sign aggregate fast_valid fast_extra ok")

# four validators with seeded test keys
rng = random.Random(7)
names = ["V1", "V2", "V3", "V4"]
sk = {n: bls.KeyGen(rng.randbytes(32)) for n in names}
pk = {n: bls.SkToPk(sk[n]) for n in names}
msg, other = b"vote: block X", b"vote: block Y"
sig = {n: bls.Sign(sk[n], msg) for n in names}
for n in names:
    assert len(pk[n]) == 48 and len(sig[n]) == 96
    print(f"key {n} {pk[n].hex()[:8]} sig {sig[n].hex()[:8]}")

signers = ["V1", "V2", "V3"]
agg = bls.Aggregate([sig[n] for n in signers])
keys = bls._AggregatePKs([pk[n] for n in signers])
assert len(agg) == 96 and len(keys) == 48
assert bls.FastAggregateVerify([pk[n] for n in signers], msg, agg)
assert bls.Verify(keys, msg, agg)  # the summed key behaves like one ordinary key
print(f"walk aggsig {agg.hex()[:8]} aggkey {keys.hex()[:8]} bytes {len(agg)} {len(keys)} pass")

signers = ["V1", "V2", "V4"]
agg = bls.Aggregate([sig[n] for n in signers])
right = bls.FastAggregateVerify([pk[n] for n in signers], msg, agg)
extra = bls.FastAggregateVerify([pk[n] for n in names], msg, agg)
word = bls.FastAggregateVerify([pk[n] for n in signers], other, agg)
assert (right, extra, word) == (True, False, False)
print(f"set V1+V2+V4 aggsig {agg.hex()[:8]} right=pass with-V3=fail other-message=fail")

# different messages: AggregateVerify takes one message per key
two = bls.Aggregate([bls.Sign(sk["V1"], msg), bls.Sign(sk["V2"], other)])
assert bls.AggregateVerify([pk["V1"], pk["V2"]], [msg, other], two)
assert not bls.FastAggregateVerify([pk["V1"], pk["V2"]], msg, two)
print("different-messages aggregate_verify=pass fast=fail")

# proof of possession checks only against the key whose secret made it
assert bls.PopVerify(pk["V1"], bls.PopProve(sk["V1"]))
assert not bls.PopVerify(pk["V1"], bls.PopProve(sk["V2"]))
print("proof own-key=pass other-key=fail")
