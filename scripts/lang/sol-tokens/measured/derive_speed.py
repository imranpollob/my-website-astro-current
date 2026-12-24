"""One-off measurement (not a sim): time 100,000 address derivations on this machine.

Run: ~/.cache/bc-venv/bin/python -s derive_speed.py
"""
import hashlib
import platform
import time

from solders.pubkey import Pubkey
from solders.token.associated import get_associated_token_address

USDC = Pubkey.from_string("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v")
N = 100_000
owners = [Pubkey.from_bytes(hashlib.sha256(b"user %d" % i).digest()) for i in range(N)]
start = time.perf_counter()
for owner in owners:
    get_associated_token_address(owner, USDC)
took = time.perf_counter() - start
print(f"{N} derivations in {took:.2f} s ({platform.machine()}, one thread, solders)")
