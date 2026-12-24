"""Shared by the sims: address derivation, pinned mainnet responses and a toy token ledger.

The rpc_*.json files were saved once from https://api.mainnet-beta.solana.com on
2026-12-24 (slot about 485335200). Nothing here touches the network. The ledger is
a toy: it keeps the fields the short talks about and applies the documented token
program rules, not the real runtime.
"""
import copy
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from solders.keypair import Keypair
from solders.pubkey import Pubkey

HERE = Path(__file__).resolve().parent
PINS = {
    "rpc_usdc_mint.json": "191f97af09700dc0399a3645f50ef6cf8778b4dc197e5f63fb459c4d4a4c55c9",
    "rpc_usdc_token_account.json": "92c85c36f688b2676059599fcbcca97a38e44476b138f72bd8b25572642b8b51",
    "rpc_min_165.json": "8fa61ac6ad280571cde288572d2e753690a3bbb6e0ecfb7314cd56f18deddec4",
}
# The pinned token account: a real mainnet USDC account, used only as a test vector.
VECTOR_ACCOUNT = "1p1xy3szSNA5j2J6Xe76jGu51r43uBpjYnWHt24ouNK"


def pinned(name):
    raw = (HERE / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINS[name], name
    return json.loads(raw)["result"]


# Program IDs, from declare_id! in the program repositories.
TOKEN = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
TOKEN_2022 = Pubkey.from_string("TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb")
ATA_PROGRAM = Pubkey.from_string("ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL")
USDC_MINT = Pubkey.from_string("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v")

UNIT = 10 ** 6  # USDC has 6 decimals, checked against the pinned mint
TOKEN_LEN = 165
RENT_165 = pinned("rpc_min_165.json")  # lamports, at the time of saving


def toy_key(label):
    """A repeatable toy key pair, the same labels as part 1. Never do this for real keys."""
    return Keypair.from_seed(hashlib.sha256(label.encode()).digest()).pubkey()


ALICE = toy_key("alice wallet")
BOB = toy_key("bob wallet")
ALICE_DEPOSIT = toy_key("exchange deposit address for alice")
BOB_DEPOSIT = toy_key("exchange deposit address for bob")


def short(key):
    return str(key)[:4] + "…"


# ---------- derivation ----------
def seeds(owner, mint, token_program=TOKEN):
    return [bytes(owner), bytes(token_program), bytes(mint)]


def pda_hash(parts, bump, program):
    """The documented program address hash, before the off-curve test."""
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    h.update(bytes([bump]))
    h.update(bytes(program))
    h.update(b"ProgramDerivedAddress")
    return Pubkey.from_bytes(h.digest())


def search(owner, mint, token_program=TOKEN):
    """Try bumps from 255 down. Returns ([(bump, address, on_curve)], address, bump)."""
    tries = []
    for bump in range(255, -1, -1):
        address = pda_hash(seeds(owner, mint, token_program), bump, ATA_PROGRAM)
        on_curve = address.is_on_curve()
        tries.append((bump, address, on_curve))
        if not on_curve:
            return tries, address, bump
    raise ValueError("no off-curve address")


def ata(owner, mint, token_program=TOKEN):
    return search(owner, mint, token_program)[1]


# ---------- the toy ledger ----------
class Refused(Exception):
    pass


@dataclass
class TokenAccount:
    mint: Pubkey
    owner: Pubkey
    amount: int
    lamports: int  # the storage deposit


@dataclass
class Mint:
    program: Pubkey
    decimals: int
    supply: int = 0


class Ledger:
    """Mints and token accounts by address. A plain wallet has no entry in `accounts`."""

    def __init__(self):
        self.mints = {}
        self.accounts = {}
        self.sol = {}  # wallet lamports

    def add_mint(self, address, program=TOKEN, decimals=6):
        self.mints[address] = Mint(program, decimals)

    def create_ata(self, payer, owner, mint, idempotent=True):
        address = ata(owner, mint, self.mints[mint].program)
        if address in self.accounts:
            if idempotent:
                return address
            raise Refused("account already exists")
        if self.sol.get(payer, 0) < RENT_165:
            raise Refused("payer cannot fund the storage deposit")
        self.sol[payer] -= RENT_165
        self.accounts[address] = TokenAccount(mint, owner, 0, RENT_165)
        return address

    def mint_to(self, address, units):
        account = self.accounts[address]
        account.amount += units
        self.mints[account.mint].supply += units

    def transfer_checked(self, signer, source, destination, mint, units, decimals):
        if source not in self.accounts or destination not in self.accounts:
            raise Refused("not a token account")
        s, d = self.accounts[source], self.accounts[destination]
        if s.mint != mint or d.mint != mint:
            raise Refused("mint mismatch")
        if decimals != self.mints[mint].decimals:
            raise Refused("decimals mismatch")
        if signer != s.owner:
            raise Refused("owner did not sign")
        if s.amount < units:
            raise Refused("insufficient funds")
        s.amount -= units
        d.amount += units

    def close(self, signer, address, refund_to):
        account = self.accounts[address]
        if signer != account.owner:
            raise Refused("owner did not sign")
        if account.amount:
            raise Refused("balance is not zero")
        self.sol[refund_to] = self.sol.get(refund_to, 0) + account.lamports
        del self.accounts[address]

    def transaction(self, steps):
        """All or nothing: run every step, or keep the old state."""
        before = copy.deepcopy((self.mints, self.accounts, self.sol))
        try:
            for step in steps:
                step(self)
        except Refused:
            self.mints, self.accounts, self.sol = before
            raise

    def total(self, mint):
        return sum(a.amount for a in self.accounts.values() if a.mint == mint)
