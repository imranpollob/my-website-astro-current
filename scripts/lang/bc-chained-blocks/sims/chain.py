"""Edit one old payment in a six-block toy chain and see what breaks."""
from _chain import FORGED, TARGET, TXS, ZERO, broken, build, copy, dsha, header, merkle, passes, show
import hashlib

# Known answers. FIPS 180-4 example "abc" (NIST, SHA256.pdf).
assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
# Bitcoin's genesis block, values and hashes asserted in Bitcoin Core's kernel/chainparams.cpp.
# The same header layout and double SHA-256 as the toy chain must give the real block hash.
root = bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]
gen = header(1, ZERO, root, 1231006505, 0x1D00FFFF, 2083236893)
assert len(gen) == 80
assert show(dsha(gen)) == "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"
print(f"genesis hash {show(dsha(gen))}")

print(f"target {TARGET}")
for t in TXS[1]:
    print(f"block 2 tx {t}")
print(f"forged tx {FORGED}")

honest, tries = build()
assert broken(honest) == [] and all(passes(b.hash()) for b in honest)
for b, t in zip(honest, tries):
    print(f"block {b.number} hash {show(b.hash())[:8]} prev {show(b.prev)[:8]} root {show(b.root())[:8]} tries {t}")

# The first guesses for block 2 all fail the test; checking a winner takes one hash.
for n in range(3):
    g = copy(honest)[1]
    g.nonce = n
    assert not passes(g.hash())
    print(f"guess {n} hash {show(g.hash())[:8]}")

# Mallory edits one payment in block 2.
forged = copy(honest)
forged[1].txs[0] = FORGED
assert forged[1].root() != honest[1].root() and forged[1].hash() != honest[1].hash()
assert not passes(forged[1].hash())  # the old proof of work no longer fits
assert broken(forged) == [3]  # only the very next link breaks at once
assert all(forged[i].header() == honest[i].header() for i in (0, 2, 3, 4, 5))
print(f"edited block 2 root {show(forged[1].root())[:8]} hash {show(forged[1].hash())[:8]} broken {broken(forged)}")

# Repair the links one at a time, hashing only (no work).
hashes = [forged[1].hash()]
for i in range(2, 6):
    forged[i].prev = forged[i - 1].hash()
    hashes.append(forged[i].hash())
    assert broken(forged) == ([i + 2] if i < 5 else [])
    assert not passes(forged[i].hash())
    print(f"repair block {i + 1} prev {show(forged[i].prev)[:8]} hash {show(forged[i].hash())[:8]} broken {broken(forged)}")
assert len(hashes) == 5  # new block hashes for blocks 2 to 6
print(f"new block hashes to make every link match {len(hashes)}")

# Now redo the work as well, block after block.
redo = []
for i in range(1, 6):
    if i > 1:
        forged[i].prev = forged[i - 1].hash()
    redo.append(forged[i].mine())
    print(f"remine block {i + 1} hash {show(forged[i].hash())[:8]} tries {redo[-1]}")
assert broken(forged) == [] and all(passes(b.hash()) for b in forged)
assert len(redo) == 5
assert min(tries + redo) > 1000  # "thousands of guesses" for every block
print(f"redo total tries {sum(redo)}")
assert 195_000 < sum(redo) < 210_000  # "about two hundred thousand hashes"
