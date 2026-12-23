"""A toy light-client bridge: real SHA-256 Merkle proof, and validator signatures modelled as names."""
import hashlib


def h(s):
    return hashlib.sha256(s.encode() if isinstance(s, str) else s).digest()


# FIPS 180-4 example: SHA-256 of "abc"
assert h("abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

VALIDATORS = ["V1", "V2", "V3", "V4"]
RECORDS = ["1 lock Alice 5", "2 lock Carol 3", "3 pay Dave 1", "4 pay Erin 2"]


def up(left, right):
    return h(left + right)


leaves = [h(r) for r in RECORDS]
pairs = [up(leaves[0], leaves[1]), up(leaves[2], leaves[3])]
root = up(*pairs)
proof = [leaves[1], pairs[1]]  # both siblings sit to the right of Alice's path


def walk(record, proof):
    node = h(record)
    steps = [node]
    for sibling in proof:
        node = up(node, sibling)
        steps.append(node)
    return steps


def believed(header_root, signed_by, record, proof):
    quorum = 3 * len(set(signed_by) & set(VALIDATORS)) > 2 * len(VALIDATORS)  # more than two thirds
    return quorum and walk(record, proof)[-1] == header_root


def short(b):
    return b.hex()[:4]


SIGNED = ["V1", "V2", "V3"]
TAMPERED = "1 lock Alice 50"
good = walk(RECORDS[0], proof)
bad = walk(TAMPERED, proof)
print(f"validators {len(VALIDATORS)}")
print(f"signed {len(SIGNED)}")
print(f"record {RECORDS[0]}")
print(f"tampered_record {TAMPERED}")
print(f"leaf {short(good[0])} sibling1 {short(proof[0])} node {short(good[1])} sibling2 {short(proof[1])} root {short(good[2])}")
print(f"header_root {short(root)}")
print(f"tampered leaf {short(bad[0])} node {short(bad[1])} root {short(bad[2])}")
assert good[-1] == root and bad[-1] != root
assert believed(root, SIGNED, RECORDS[0], proof)
assert not believed(root, ["V1", "V2"], RECORDS[0], proof)
assert not believed(root, SIGNED, TAMPERED, proof)
# a relayer that invents its own header gets no validator signatures
fake = walk("1 lock Mallory 100", proof)[-1]
assert not believed(fake, [], "1 lock Mallory 100", proof)
print("three_of_four accepted")
print("two_of_four refused")
print("tampered refused")
print("unsigned_header refused")
