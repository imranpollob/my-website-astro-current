"""The two guards: blockhash age and the status cache. And why a rebuilt copy is a new payment."""
from solders.keypair import Keypair

from _facts import MAX_PROCESSING_AGE, TARGET_SLOT_MS, WINDOW_SECONDS
from _toy import ALICE, HOT, SOL, Chain, toy_hash, withdrawal

# Library sanity check: RFC 8032 section 7.1, Ed25519 TEST 1 (empty message).
key = Keypair.from_seed(bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"))
assert bytes(key.pubkey()).hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
assert bytes(key.sign_message(b"")).hex() == (
    "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
    "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")

# The age rule: age 150 passes, age 151 fails.
chain = Chain(1000)
blockhash, last_valid = chain.latest()
a = withdrawal(blockhash)
assert chain.check(a, 1000 + 1 + MAX_PROCESSING_AGE) == "ok"
assert chain.check(a, 1000 + 1 + MAX_PROCESSING_AGE + 1) == "BlockhashNotFound"
print(f"max processing age {MAX_PROCESSING_AGE} blocks; age 150 passes, age 151 fails")
print(f"window at {TARGET_SLOT_MS} ms a block: {WINDOW_SECONDS} s; last valid block height {last_valid}")
assert WINDOW_SECONDS == 30 and last_valid == 1150

# Same bytes: signing the same message again gives the same signature, and it lands once.
assert bytes(withdrawal(blockhash)) == bytes(a)
assert chain.submit(a) == "ok"
chain.new_block()
assert [chain.submit(a) for _ in range(2)] == ["AlreadyProcessed"] * 2
while chain.height < 1200:
    chain.new_block()
assert chain.submit(a) == "BlockhashNotFound"  # still in the cache, but too old comes first
assert len(chain.landed) == 1
print("same bytes: 1 landed, copies AlreadyProcessed, then too old")

# A delayed first copy that arrives after its window never lands.
late = Chain(1000)
b = withdrawal(late.latest()[0])
while late.height < 1200:
    late.new_block()
assert late.submit(b) == "BlockhashNotFound" and not late.landed
print("first arrival after the window: rejected")

# A rebuilt copy: new blockhash, new message, new signature. While the old one is valid, both land.
chain = Chain(1000)
old = withdrawal(chain.latest()[0])
for _ in range(50):
    chain.new_block()
new = withdrawal(chain.latest()[0])
assert old.signatures[0] != new.signatures[0]
assert chain.submit(new) == "ok"
chain.new_block()
assert chain.submit(old) == "ok"
paid = sum(5 for _ in chain.landed)
assert paid == 10
print(f"rebuilt after 50 blocks: both landed, Alice got {paid} SOL for one tap")

# A skipped or slow slot: a wall clock is not the block height. Toy example: blocks 210 ms apart
# on average and one slot in twenty skipped.
slot_ms, skip_every = 210, 20
slots = WINDOW_SECONDS * 1000 // slot_ms
blocks = slots - slots // skip_every
assert blocks < MAX_PROCESSING_AGE
print(f"toy timer: after {WINDOW_SECONDS} s only {blocks} of {MAX_PROCESSING_AGE} blocks")

# A lookup without history search misses an old payment: a sender that was down for a while.
chain = Chain(1000)
c = withdrawal(chain.latest()[0])
assert chain.submit(c) == "ok"
HOUR = 3600 * 1000 // TARGET_SLOT_MS  # blocks in an hour at the target slot time
for _ in range(HOUR):
    chain.new_block()
assert chain.status(c.signatures[0], search_history=False) is None
assert chain.status(c.signatures[0], search_history=True) == 1001
again = withdrawal(chain.latest()[0])
assert chain.submit(again) == "ok" and len(chain.landed) == 2
print(f"after {HOUR} blocks: recent search finds nothing, history search finds block 1001")
print("rebuilding on the empty answer pays twice")
