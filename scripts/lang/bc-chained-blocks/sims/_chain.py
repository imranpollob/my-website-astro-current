"""A toy chain of six blocks: real 80-byte Bitcoin header layout and double SHA-256, but a very easy target."""
import hashlib
import struct

ZERO = bytes(32)
TARGET = "0000"  # toy: a block counts if its hash (as displayed) starts with this
TXS = [
    ["Alice pays Bob 2", "Carol pays Alice 1"],
    ["Mallory pays Bob 5", "Alice pays Carol 2"],
    ["Bob pays Alice 1", "Carol pays Bob 3"],
    ["Alice pays Carol 4", "Bob pays Carol 1"],
    ["Carol pays Alice 2", "Alice pays Bob 1"],
    ["Bob pays Carol 2", "Carol pays Bob 1"],
]
FORGED = "Mallory pays Mallory 5"


def dsha(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def merkle(txs):
    level = [dsha(t.encode()) for t in txs]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [dsha(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]


def header(version, prev, root, time, bits, nonce):
    return struct.pack("<I32s32sIII", version, prev, root, time, bits, nonce)


class Block:
    def __init__(self, number, prev, txs, nonce=0):
        self.number, self.prev, self.txs, self.nonce = number, prev, list(txs), nonce

    def root(self):
        return merkle(self.txs)

    def header(self):
        return header(1, self.prev, self.root(), 1_700_000_000 + 600 * self.number, 0x1F00FFFF, self.nonce)

    def hash(self):
        return dsha(self.header())

    def mine(self):
        """Search nonces from zero until the hash passes; return how many hashes that took."""
        self.nonce = 0
        while not passes(self.hash()):
            self.nonce += 1
        return self.nonce + 1


def show(h):
    """Bitcoin shows a block hash with its bytes reversed."""
    return h[::-1].hex()


def passes(h):
    return show(h).startswith(TARGET)


def build():
    """Six mined blocks and the number of hashes each took."""
    chain, tries, prev = [], [], ZERO
    for n, txs in enumerate(TXS, 1):
        b = Block(n, prev, txs)
        tries.append(b.mine())
        chain.append(b)
        prev = b.hash()
    return chain, tries


def copy(chain):
    return [Block(b.number, b.prev, b.txs, b.nonce) for b in chain]


def broken(chain):
    """Numbers of the blocks whose stored parent hash is not the hash of the block before."""
    return [b.number for a, b in zip(chain, chain[1:]) if b.prev != a.hash()]
