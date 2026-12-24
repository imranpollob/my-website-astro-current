"""Shared constants, cast and fee rules for the sol-fees sims. Every constant names its fetched source.

Fee rules are for legacy and version zero transactions (version one states the priority fee differently).
"""
import hashlib
import json
from pathlib import Path

from solders.compute_budget import ID as BUDGET, set_compute_unit_limit, set_compute_unit_price
from solders.hash import Hash
from solders.instruction import Instruction
from solders.keypair import Keypair
from solders.message import Message
from solders.pubkey import Pubkey
from solders.system_program import ID as SYSTEM, TransferParams, transfer

HERE = Path(__file__).resolve().parent

# solana.com docs core/fees (index, fee-structure)
BASE_FEE = 5000                 # lamports per signature
BURN_PERCENT = 50               # of the base fee; the priority fee all goes to the validator
MICRO = 1_000_000               # micro-lamports per lamport
# solana.com docs core/fees/compute-budget
NON_BUILTIN_CU = 200_000        # default limit per non-builtin instruction
BUILTIN_CU = 3_000              # default limit per builtin instruction
MAX_CU = 1_400_000
BUILTINS = {SYSTEM, BUDGET}     # the only builtins this example uses
BLOCK_CU = 50_000_000           # at 200 ms slots with SIMD-0286, at the time of writing
ACCOUNT_CU = 20_000_000         # per writable account per block, same
# Agave v3.1.8 cost-model/src/block_cost_limits.rs and the compute-budget page
SIGNATURE_COST = 30 * 24
WRITE_LOCK_COST = 30 * 10
DATA_BYTES_PER_CU = 140 // 30
# solana-sdk fee-structure: 8 units per 32 KiB of the loaded-accounts limit, whose default is 64 MiB
LOADED_COST = (64 * 1024 * 1024 // (32 * 1024)) * 8
# solana.com docs core/constants-reference
MAX_PROCESSING_AGE = 150        # blocks a blockhash stays usable

# Cast, the same as the sol-transactions sims. Keys and the blockhash are made up.
MEMO = Pubkey.from_string("Memo4c2pN8afCj432Lb7RMVKi9PbQnnW7ewFFaV3oAH")
SOL = 1_000_000_000
AMOUNT = 2 * SOL
WID = "wd-7421"


def key(name: str) -> Keypair:
    return Keypair.from_seed(hashlib.sha256(name.encode()).digest())


HOT = key("hot wallet")
ALICE = key("alice").pubkey()
BLOCKHASH = Hash(hashlib.sha256(b"made-up recent blockhash").digest())


def withdrawal(price: int | None = None, limit: int | None = None) -> Message:
    ixs = []
    if limit is not None:
        ixs.append(set_compute_unit_limit(limit))
    if price is not None:
        ixs.append(set_compute_unit_price(price))
    ixs.append(transfer(TransferParams(from_pubkey=HOT.pubkey(), to_pubkey=ALICE, lamports=AMOUNT)))
    ixs.append(Instruction(MEMO, WID.encode(), []))
    return Message.new_with_blockhash(ixs, HOT.pubkey(), BLOCKHASH)


def budget_of(msg: Message) -> tuple[int, int]:
    """(unit price, unit limit) read back from the message bytes, with the documented defaults."""
    price, limit, default = 0, None, 0
    for ix in msg.instructions:
        program, data = msg.account_keys[ix.program_id_index], bytes(ix.data)
        default += BUILTIN_CU if program in BUILTINS else NON_BUILTIN_CU
        if program == BUDGET and data[0] == 2:      # SetComputeUnitLimit(u32)
            limit = int.from_bytes(data[1:5], "little")
        if program == BUDGET and data[0] == 3:      # SetComputeUnitPrice(u64)
            price = int.from_bytes(data[1:9], "little")
    return price, min(default if limit is None else limit, MAX_CU)


def priority_fee(price: int, limit: int) -> int:
    """Agave compute_budget_limits.rs get_prioritization_fee: integer ceiling."""
    return (price * limit + MICRO - 1) // MICRO


def total_fee(msg: Message) -> int:
    price, limit = budget_of(msg)
    return msg.header.num_required_signatures * BASE_FEE + priority_fee(price, limit)


def writable(msg: Message) -> list[Pubkey]:
    h, n = msg.header, len(msg.account_keys)
    signed, ro_signed = h.num_required_signatures, h.num_readonly_signed_accounts
    return [k for i, k in enumerate(msg.account_keys)
            if i < signed - ro_signed or signed <= i < n - h.num_readonly_unsigned_accounts]


def cost(msg: Message) -> int:
    """Scheduler cost: signatures + write locks + data bytes + unit limit + loaded-accounts limit."""
    data = sum(len(bytes(ix.data)) for ix in msg.instructions)
    return (msg.header.num_required_signatures * SIGNATURE_COST + len(writable(msg)) * WRITE_LOCK_COST
            + data // DATA_BYTES_PER_CU + budget_of(msg)[1] + LOADED_COST)


def rank(prio_lamports: int, tx_cost: int, signatures: int = 1) -> int:
    """solana.com fee-structure: reward * 1,000,000 / (cost + 1); reward = priority fee + unburned base fee."""
    reward = prio_lamports + signatures * BASE_FEE * (100 - BURN_PERCENT) // 100
    return reward * MICRO // (tx_cost + 1)


PINNED = dict(
    response="f5d638c68ce6f57e440504bdc16b288a54ae0903d346ffa18ed85a0fa88f3e79",   # limit 1,400,000
    sized="9eead6358a0a31be4bbea99eca932a7fdf37363964665207fab7e964b5c3de28",      # limit 797
    short="bf6150fe2d465ab9f39c6e0df7d2b39731646dc5a7e00b226acdacc6a5636a3b",      # limit 700
)
FILES = dict(response="simulate_response.json", sized="simulate_797.json", short="simulate_700.json")


def simulated(which: str = "response") -> dict:
    """A saved simulateTransaction response (see ../measure/simulate.py), checked against its SHA-256."""
    raw = (HERE / FILES[which]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINNED[which]
    return json.loads(raw)["result"]["value"]
