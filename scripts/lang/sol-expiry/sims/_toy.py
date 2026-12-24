"""A toy Solana chain for one hot wallet: blockhash age, the status cache, history, durable nonces.

Keys, messages and signatures are real (solders). The chain, the network and the times are a toy:
every block is final at once (no forks), and blockhashes are SHA-256 of a block number.
"""
import hashlib

from solders.hash import Hash
from solders.keypair import Keypair
from solders.message import Message
from solders.pubkey import Pubkey
from solders.system_program import TransferParams, transfer
from solders.transaction import Transaction

from _facts import MAX_PROCESSING_AGE, MAX_RECENT_BLOCKHASHES

SOL = 1_000_000_000
HOT = Keypair.from_seed(hashlib.sha256(b"toy exchange hot wallet").digest())
ALICE = Keypair.from_seed(hashlib.sha256(b"toy alice").digest()).pubkey()


def toy_hash(label):
    return Hash.from_bytes(hashlib.sha256(label.encode()).digest())


def block_hash(height):
    return toy_hash(f"toy block {height}")


def withdrawal(blockhash, lamports=5 * SOL, to=ALICE):
    """Sign a transfer from the hot wallet to Alice with this blockhash."""
    ix = transfer(TransferParams(from_pubkey=HOT.pubkey(), to_pubkey=to, lamports=lamports))
    return Transaction([HOT], Message.new_with_blockhash([ix], HOT.pubkey(), blockhash), blockhash)


class Chain:
    def __init__(self, height=1000):
        self.height = height  # height of the newest block
        self.born = {block_hash(height): height}
        self.cache = {}  # message bytes -> block height, kept only for recent blocks
        self.history = {}  # signature -> block height, kept for good
        self.landed = []  # (signature, block height)

    def latest(self):
        """getLatestBlockhash: the newest blockhash and its last valid block height."""
        return block_hash(self.height), self.height + MAX_PROCESSING_AGE

    def new_block(self):
        self.height += 1
        self.born[block_hash(self.height)] = self.height
        old = self.height - MAX_RECENT_BLOCKHASHES
        self.cache = {m: h for m, h in self.cache.items() if h > old}

    def check(self, tx, block):
        """Would block number `block` take this transaction? The age is counted as Agave counts it:
        0 for the parent block's hash."""
        born = self.born.get(tx.message.recent_blockhash)
        if born is None or (block - 1) - born > MAX_PROCESSING_AGE:
            return "BlockhashNotFound"
        if bytes(tx.message) in self.cache:
            return "AlreadyProcessed"
        return "ok"

    def submit(self, tx):
        """The transaction reaches the leader, which is building the next block."""
        result = self.check(tx, self.height + 1)
        if result == "ok":
            self.cache[bytes(tx.message)] = self.height + 1
            self.history[tx.signatures[0]] = self.height + 1
            self.landed.append((tx.signatures[0], self.height + 1))
        return result

    def status(self, signature, search_history):
        """getSignatureStatuses: by default only recent blocks are searched."""
        h = self.history.get(signature)
        if h is None or h > self.height:
            return None
        if not search_history and h <= self.height - MAX_RECENT_BLOCKHASHES:
            return None
        return h
