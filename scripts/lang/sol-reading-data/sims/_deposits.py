"""Shared by the sims: the pinned real block, and one deposit parser for real and toy blocks.

The pinned file is one finalized mainnet block, saved once on 2026-12-24 from
https://api.mainnet.solana.com and never fetched again:
  getBlock(485335160, encoding jsonParsed, transactionDetails accounts,
           maxSupportedTransactionVersion 1, rewards false, commitment finalized)
The file holds the response bytes, gzipped with no name or time stamp.
"""
import gzip
import hashlib
import json
from pathlib import Path

from solders.pubkey import Pubkey

SLOT = 485335160
FILE = Path(__file__).with_name(f"block-{SLOT}.json.gz")
SHA_GZ = "a472823c352678008882dccfe1f133d76248a69ac8e145593abb7c7ffdd6a998"
SHA_RAW = "d562bfa4302724efc3553a58991696aa711afc67762180b87ac6a846619c68fa"

USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
UNIT = 1_000_000  # USDC has 6 decimals; asserted against the block in real_block.py
TOKEN_PROGRAM = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
ATA_PROGRAM = Pubkey.from_string("ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL")


def load():
    packed = FILE.read_bytes()
    assert hashlib.sha256(packed).hexdigest() == SHA_GZ
    raw = gzip.decompress(packed)
    assert hashlib.sha256(raw).hexdigest() == SHA_RAW
    return len(raw), json.loads(raw)["result"]


def ata(owner, mint=USDC):
    """The associated token account of an owner, for a classic Token program mint."""
    seeds = [bytes(Pubkey.from_string(owner)), bytes(TOKEN_PROGRAM), bytes(Pubkey.from_string(mint))]
    return str(Pubkey.find_program_address(seeds, ATA_PROGRAM)[0])


def keys(tx):
    return [k["pubkey"] for k in tx["transaction"]["accountKeys"]]


def balances(tx, when, mint=USDC):
    """accountIndex -> raw integer amount, for one mint. when is 'pre' or 'post'."""
    return {b["accountIndex"]: int(b["uiTokenAmount"]["amount"])
            for b in tx["meta"][when + "TokenBalances"] if b["mint"] == mint}


def changes(tx, mint=USDC):
    """token account address -> net change. A missing side counts as zero."""
    pre, post, k = balances(tx, "pre", mint), balances(tx, "post", mint), keys(tx)
    return {k[i]: post.get(i, 0) - pre.get(i, 0) for i in sorted(set(pre) | set(post))}


def deposits(block, watched, mint=USDC):
    """Money that arrived in watched token accounts: (signature, account, amount)."""
    found = []
    for tx in block["transactions"]:
        if tx["meta"]["err"] is not None:
            continue  # nothing moved, whatever the instructions say
        for account, change in changes(tx, mint).items():
            if account in watched and change > 0:
                found.append((tx["transaction"]["signatures"][0], account, change))
    return found


def usdc(amount):
    s = f"{amount / UNIT:.6f}".rstrip("0").rstrip(".")
    return s
