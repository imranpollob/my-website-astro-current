"""Shared cast and builders for the sol-transactions sims. Keys and the blockhash are made up."""
import hashlib

from solders.hash import Hash
from solders.instruction import Instruction
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.system_program import ID as SYSTEM, TransferParams, transfer

# Program id as printed in solana.com "Payment with memo" (Memo program).
MEMO = Pubkey.from_string("Memo4c2pN8afCj432Lb7RMVKi9PbQnnW7ewFFaV3oAH")
# solana-sdk packet/src/lib.rs: 1280 - 40 - 8. Legacy and v0.
PACKET = 1280 - 40 - 8
V1_MAX = 4096          # solana.com versioned transactions, v1
MAX_ACCOUNTS = 64      # solana.com transactions, limits table
BASE_FEE = 5000        # lamports per signature, solana.com fees
SOL = 1_000_000_000
AMOUNT = 2 * SOL
WID = "wd-7421"


def key(name: str) -> Keypair:
    return Keypair.from_seed(hashlib.sha256(name.encode()).digest())


HOT = key("hot wallet")
ALICE = key("alice").pubkey()
BLOCKHASH = Hash(hashlib.sha256(b"made-up recent blockhash").digest())


def payee(i: int) -> Pubkey:
    return key(f"payee-{i}").pubkey()


def pay(to: Pubkey, lamports: int = AMOUNT) -> Instruction:
    return transfer(TransferParams(from_pubkey=HOT.pubkey(), to_pubkey=to, lamports=lamports))


def memo(text: str = WID) -> Instruction:
    return Instruction(MEMO, text.encode(), [])


def compact_len(n: int) -> int:
    return 1 if n < 128 else 2 if n < 16384 else 3
