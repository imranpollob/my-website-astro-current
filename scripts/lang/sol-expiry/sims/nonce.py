"""A durable nonce: the stored value stands in for the blockhash. Toy runtime, real messages."""
from solders.hash import Hash
from solders.keypair import Keypair
from solders.message import Message
from solders.system_program import (AdvanceNonceAccountParams, TransferParams, advance_nonce_account,
                                    transfer)
from solders.transaction import Transaction

from _toy import ALICE, HOT, SOL, Chain, toy_hash

SYSTEM = transfer(TransferParams(from_pubkey=HOT.pubkey(), to_pubkey=ALICE, lamports=1)).program_id
NONCE_ACCOUNT = Keypair.from_seed(bytes([7]) * 32).pubkey()
COLD = Keypair.from_seed(bytes([9]) * 32)  # the nonce authority, kept offline


class NonceAccount:
    def __init__(self):
        self.round = 0
        self.value = toy_hash("nonce 0")

    def advance(self):
        self.round += 1
        self.value = toy_hash(f"nonce {self.round}")


def signed(value):
    """Build as the docs say: advance instruction first, stored value as the recent blockhash."""
    ixs = [advance_nonce_account(AdvanceNonceAccountParams(nonce_pubkey=NONCE_ACCOUNT, authorized_pubkey=COLD.pubkey())),
           transfer(TransferParams(from_pubkey=HOT.pubkey(), to_pubkey=ALICE, lamports=5 * SOL))]
    return Transaction([HOT, COLD], Message.new_with_blockhash(ixs, HOT.pubkey(), value), value)


def process(tx, account):
    """No age check for a nonce transaction: only the stored value has to match, however late."""
    first = tx.message.instructions[0]
    keys = tx.message.account_keys
    assert keys[first.program_id_index] == SYSTEM and bytes(first.data) == (4).to_bytes(4, "little")
    assert keys[first.accounts[0]] == NONCE_ACCOUNT
    if tx.message.recent_blockhash != account.value:
        return "rejected"
    account.advance()
    return "lands"


acc = NonceAccount()
tx = signed(acc.value)
assert Chain().check(tx, 100_000) == "BlockhashNotFound"  # the value is no recent blockhash
assert process(tx, acc) == "lands"
assert process(tx, acc) == "rejected"
print("signed offline: no blockhash age applies, it lands once and a replay is rejected")

acc = NonceAccount()
tx = signed(acc.value)
acc.advance()  # the authority advances the nonce to call the approval off
assert process(tx, acc) == "rejected"
print("nonce advanced first: the old signed bytes are dead")

acc = NonceAccount()
tx = signed(acc.value)
assert process(tx, acc) == "lands"
print("nonce not advanced: the signed bytes are still good")
