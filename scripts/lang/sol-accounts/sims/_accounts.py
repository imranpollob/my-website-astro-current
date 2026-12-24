"""Shared by the sims: pinned mainnet RPC responses and a toy account model.

The rpc_*.json files were saved once from https://api.mainnet-beta.solana.com on
2026-12-24 (slot about 485329500). Nothing here touches the network. The account
model is a toy: it keeps the four fields the short talks about and applies the
documented owner rules, not the real runtime.
"""
import base64
import copy
import hashlib
import json
import struct
from dataclasses import dataclass
from pathlib import Path

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.token.associated import get_associated_token_address

HERE = Path(__file__).resolve().parent
PINS = {
    "rpc_min_0.json": "1a9ccd4218098764263f2e9cfa7172b9640ad8e25ecbd817f2b30ac99dce1c04",
    "rpc_min_165.json": "8fa61ac6ad280571cde288572d2e753690a3bbb6e0ecfb7314cd56f18deddec4",
    "rpc_min_82.json": "d5ec038c23f9466f06d87d791251f01073164a7569e3b07a81d8776e8de40cf6",
    "rpc_rent_sysvar.json": "f1ba9db03566f49e818f5bd43015564108d09be7b67bed68bee2ff12c8b7de69",
    "rpc_usdc_mint.json": "5059d01f2f8e9477860196eab563605fe5a3da2f028df0c04990c11ca620264c",
}


def pinned(name):
    raw = (HERE / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINS[name], name
    return json.loads(raw)["result"]


SYSTEM = Pubkey.from_string("11111111111111111111111111111111")
TOKEN = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
USDC_MINT = Pubkey.from_string("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v")


def toy_key(label):
    """A repeatable toy key pair. Never do this for real keys."""
    return Keypair.from_seed(hashlib.sha256(label.encode()).digest()).pubkey()


# ---------- rent ----------
def rent_sysvar():
    """(lamports per byte, exemption threshold) from the pinned rent sysvar."""
    value = pinned("rpc_rent_sysvar.json")["value"]
    data = base64.b64decode(value["data"][0])
    assert len(data) == 17
    rate, threshold, _burn = struct.unpack("<QdB", data)
    return rate, threshold


OVERHEAD = 128  # ACCOUNT_STORAGE_OVERHEAD in the SDK's rent crate
RATE, THRESHOLD = rent_sysvar()
assert THRESHOLD == 1.0


def minimum_balance(data_len):
    return int((OVERHEAD + data_len) * RATE * THRESHOLD)


# ---------- token account layout (the Token program's 165 bytes) ----------
TOKEN_LEN = 165


def token_data(mint, owner, amount):
    data = bytes(mint) + bytes(owner) + struct.pack("<Q", amount)
    data += bytes(36) + bytes([1])  # no delegate, state = initialized
    return data + bytes(TOKEN_LEN - len(data))


def decode_token(data):
    assert len(data) == TOKEN_LEN
    mint = Pubkey.from_bytes(data[0:32])
    owner = Pubkey.from_bytes(data[32:64])
    (amount,) = struct.unpack("<Q", data[64:72])
    return mint, owner, amount


# ---------- toy accounts and the owner rule ----------
@dataclass
class Account:
    lamports: int
    data: bytes
    owner: Pubkey  # the program owner
    executable: bool = False


class Rejected(Exception):
    pass


def run(accounts, program, writes):
    """Apply one toy transaction by `program`: a list of (address, field, value).

    All or nothing. Only the owner program may change data or take lamports;
    any program may add lamports.
    """
    after = copy.deepcopy(accounts)
    for address, field, value in writes:
        account = after[address]
        if field == "data" and value != account.data and account.owner != program:
            raise Rejected("ExternalAccountDataModified")
        if field == "lamports" and value < account.lamports and account.owner != program:
            raise Rejected("ExternalAccountLamportSpend")
        setattr(account, field, value)
    return after


# ---------- the deposit story ----------
UNIT = 10 ** 6  # USDC has 6 decimals, checked against the pinned mint
LAMPORTS_PER_SOL = 10 ** 9
DEPOSIT_SOL = 10_000_000  # toy: the deposit address holds 0.01 SOL

ALICE = toy_key("alice wallet")
DEPOSIT = toy_key("exchange deposit address for alice")
ALICE_ATA = get_associated_token_address(ALICE, USDC_MINT)
DEPOSIT_ATA = get_associated_token_address(DEPOSIT, USDC_MINT)


def start():
    rent = minimum_balance(TOKEN_LEN)
    return {
        DEPOSIT: Account(DEPOSIT_SOL, b"", SYSTEM),
        ALICE_ATA: Account(rent, token_data(USDC_MINT, ALICE, 100 * UNIT), TOKEN),
        DEPOSIT_ATA: Account(rent, token_data(USDC_MINT, DEPOSIT, 0), TOKEN),
    }


def amount(accounts, address):
    return decode_token(accounts[address].data)[2]


def transfer(accounts, source, destination, units):
    """The Token program moves units between two token accounts of one mint."""
    s_mint, s_owner, s_amount = decode_token(accounts[source].data)
    d_mint, d_owner, d_amount = decode_token(accounts[destination].data)
    assert s_mint == d_mint and s_amount >= units
    return run(accounts, TOKEN, [
        (source, "data", token_data(s_mint, s_owner, s_amount - units)),
        (destination, "data", token_data(d_mint, d_owner, d_amount + units)),
    ])
