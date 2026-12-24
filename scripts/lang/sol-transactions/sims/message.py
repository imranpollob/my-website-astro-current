"""The exchange's withdrawal: a SOL transfer plus a memo, as one signed legacy transaction."""
from solders.message import Message
from solders.transaction import VersionedTransaction

from _common import (ALICE, AMOUNT, BLOCKHASH, HOT, MEMO, SYSTEM, WID, compact_len, memo, pay)

msg = Message.new_with_blockhash([pay(ALICE), memo()], HOT.pubkey(), BLOCKHASH)
tx = VersionedTransaction(msg, [HOT])
keys = list(msg.account_keys)
names = {HOT.pubkey(): "hot", ALICE: "alice", SYSTEM: "system", MEMO: "memo"}
h = msg.header
print("keys", " ".join(names[k] for k in keys))
print("header", h.num_required_signatures, h.num_readonly_signed_accounts, h.num_readonly_unsigned_accounts)

# Four groups, in order: signer writable, signer read-only, writable, read-only.
ns, rs, ru = h.num_required_signatures, h.num_readonly_signed_accounts, h.num_readonly_unsigned_accounts
groups = [ns - rs, rs, len(keys) - ns - ru, ru]
print("groups", *groups)
assert keys[0] == HOT.pubkey() and ns == 1          # fee payer: index 0, the only signer
assert groups == [1, 0, 1, 2]
assert keys[1] == ALICE and set(keys[2:]) == {SYSTEM, MEMO}

data = []
for n, ix in enumerate(msg.instructions):
    accts = list(ix.accounts)
    d = bytes(ix.data)
    print(f"instruction {n} program {ix.program_id_index} accounts {accts} data {len(d)} bytes")
    data.append((ix.program_id_index, accts, d))
assert keys[data[0][0]] == SYSTEM and [keys[i] for i in data[0][1]] == [HOT.pubkey(), ALICE]
assert int.from_bytes(data[0][2][:4], "little") == 2            # System transfer
assert int.from_bytes(data[0][2][4:], "little") == AMOUNT
assert keys[data[1][0]] == MEMO and data[1][1] == [] and data[1][2] == WID.encode()
print("transfer data action", int.from_bytes(data[0][2][:4], "little"), "amount", int.from_bytes(data[0][2][4:], "little"))
print("memo data", data[1][2].decode())

# Size, by the doc's formula and by serializing.
ix_bytes = [1 + compact_len(len(a)) + len(a) + compact_len(len(d)) + len(d) for _, a, d in data]
parts = [("signatures", compact_len(ns) + 64 * ns), ("header", 3),
         ("accounts", compact_len(len(keys)) + 32 * len(keys)), ("blockhash", 32),
         ("instructions", compact_len(len(data)) + sum(ix_bytes))]
for name, size in parts:
    print("size", name, size)
total = sum(s for _, s in parts)
assert total == len(bytes(tx))
print("size total", total)

# The signature covers the message bytes. Change the amount and it no longer matches.
body = bytes(msg)
sig = tx.signatures[0]
assert len(bytes(sig)) == 64 and sig.verify(HOT.pubkey(), body)
forged = bytearray(body)
at = body.index(AMOUNT.to_bytes(8, "little"))
forged[at:at + 8] = (AMOUNT + 1_000_000_000).to_bytes(8, "little")
assert not sig.verify(HOT.pubkey(), bytes(forged))
print("signature bytes 64 verifies yes after amount change no")
print("txid prefix", str(sig)[:6])
print("short hot", str(HOT.pubkey())[:4], "alice", str(ALICE)[:4])
