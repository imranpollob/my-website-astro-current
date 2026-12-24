"""One-off, not run by the checker: ask a public RPC to SIMULATE the example withdrawal. Sends nothing to the chain.

Usage: ~/.cache/bc-venv/bin/python -I simulate.py <rpc url> <any funded system address> [unit limit, default 1400000]
Saved in ../sims/: simulate_response.json (default), simulate_797.json and simulate_700.json.
The fee payer only has to hold SOL: sigVerify is off and nothing is signed or submitted. The other values are the
sol-transactions cast (Alice, 2 SOL, memo wd-7421).
"""
import base64
import hashlib
import json
import sys
import urllib.request

from solders.compute_budget import set_compute_unit_limit, set_compute_unit_price
from solders.hash import Hash
from solders.instruction import Instruction
from solders.keypair import Keypair
from solders.message import Message
from solders.pubkey import Pubkey
from solders.system_program import TransferParams, transfer
from solders.transaction import Transaction

MEMO = Pubkey.from_string("Memo4c2pN8afCj432Lb7RMVKi9PbQnnW7ewFFaV3oAH")
url, payer = sys.argv[1], Pubkey.from_string(sys.argv[2])
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 1_400_000
alice = Keypair.from_seed(hashlib.sha256(b"alice").digest()).pubkey()
ixs = [set_compute_unit_limit(limit), set_compute_unit_price(10_000),
       transfer(TransferParams(from_pubkey=payer, to_pubkey=alice, lamports=2_000_000_000)),
       Instruction(MEMO, b"wd-7421", [])]
tx = Transaction.new_unsigned(Message.new_with_blockhash(ixs, payer, Hash.default()))
body = {"jsonrpc": "2.0", "id": 1, "method": "simulateTransaction",
        "params": [base64.b64encode(bytes(tx)).decode(),
                   {"encoding": "base64", "sigVerify": False, "replaceRecentBlockhash": True}]}
req = urllib.request.Request(url, json.dumps(body).encode(),
                             {"Content-Type": "application/json", "User-Agent": "sim-client"})
print(urllib.request.urlopen(req, timeout=30).read().decode().strip())
