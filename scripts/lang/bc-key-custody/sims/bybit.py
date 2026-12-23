"""Decode the request in the Bybit attack, from NCC Group's technical analysis, and model why it was fatal.

NCC: to = the attacker's contract, data = a call shaped like an ERC-20 transfer, operation = 1
(delegatecall). The attacker's "transfer" wrote its first argument into storage slot 0, and slot 0 of
the wallet held the address of the wallet's logic.
"""
from Crypto.Hash import keccak


def k256(b):
    return keccak.new(digest_bits=256, data=b).hexdigest()


assert k256(b"") == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"

TO = "0x96221423681A6d52E184D440a8eFCEbB105C7242"
NEW_LOGIC = "0xbDd077f651EBe7f7b3cE16fe5F2b025BE2969516"
OPERATION = 1
DATA = "a9059cbb" + "0" * 24 + NEW_LOGIC[2:].lower() + "0" * 64

selector = k256(b"transfer(address,uint256)")[:8]
assert DATA[:8] == selector == "a9059cbb"
assert len(DATA) == 2 * (4 + 32 + 32)
recipient, amount = "0x" + DATA[8 + 24:8 + 64], int(DATA[8 + 64:], 16)
assert recipient == NEW_LOGIC.lower() and amount == 0
print(f"selector {selector} = transfer(address,uint256)")
print(f"to {TO}")
print(f"data: transfer({NEW_LOGIC}, {amount})")
print(f"operation {OPERATION} (delegatecall)")


def run(operation):
    """A call runs the code on the target's own storage; a delegatecall runs it on the caller's storage."""
    wallet, target = {0: "the wallet's real logic"}, {}
    storage = wallet if operation == 1 else target
    storage[0] = recipient          # the whole body of the attacker's "transfer"
    return wallet[0]


assert run(0) == "the wallet's real logic"
assert run(1) == NEW_LOGIC.lower()
print("as a call: the wallet is unchanged")
print("as a delegatecall: the wallet's logic pointer is now the attacker's")
