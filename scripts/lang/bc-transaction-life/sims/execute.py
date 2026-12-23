"""Running a transaction: a transfer that works, and a contract call that reverts.

Order follows the yellow paper, section 6: the nonce goes up and the up-front gas cost is taken first
(irreversibly), then the call runs, then unused gas comes back. A revert undoes the call only.
The 30,000 gas of the reverted ticket call is a toy figure.
"""
import copy

from _tx import ETHER, GWEI, TRANSFER_GAS, ether, settle

BASE = 10 * GWEI
TIP = 2 * GWEI
MAX_FEE = 15 * GWEI
TICKET_GAS = 30_000


def apply(state, tx, gas_used, reverts):
    s = copy.deepcopy(state)
    sender = s[tx["from"]]
    assert tx["nonce"] == sender["nonce"], "wrong nonce"
    assert sender["balance"] >= tx["gas_limit"] * tx["max_fee"] + tx["value"], "cannot afford it"
    fee = settle(tx, BASE, gas_used)
    sender["nonce"] += 1
    sender["balance"] -= fee["paid"]
    if not reverts:
        sender["balance"] -= tx["value"]
        s[tx["to"]]["balance"] += tx["value"]
    receipt = {"status": 0 if reverts else 1, "gas_used": gas_used}
    return s, receipt, fee


START = {"Alice": {"balance": 5 * ETHER, "nonce": 0},
         "Bob": {"balance": 2 * ETHER, "nonce": 0},
         "Tickets": {"balance": 0, "nonce": 1}}
PAY = {"from": "Alice", "to": "Bob", "value": ETHER, "nonce": 0,
       "gas_limit": TRANSFER_GAS, "max_fee": MAX_FEE, "tip": TIP}
BUY = {"from": "Alice", "to": "Tickets", "value": ETHER, "nonce": 0,
       "gas_limit": 50_000, "max_fee": MAX_FEE, "tip": TIP}

PAID, PAID_RECEIPT, PAID_FEE = apply(START, PAY, TRANSFER_GAS, reverts=False)
FAILED, FAILED_RECEIPT, FAILED_FEE = apply(START, BUY, TICKET_GAS, reverts=True)

assert PAID_RECEIPT["status"] == 1 and FAILED_RECEIPT["status"] == 0
assert PAID["Alice"]["balance"] == 5 * ETHER - ETHER - PAID_FEE["paid"]
assert PAID["Bob"]["balance"] == 3 * ETHER and PAID["Alice"]["nonce"] == 1
# the revert: the value stays with Alice, the fee and the nonce do not come back
assert FAILED["Tickets"]["balance"] == 0
assert FAILED["Alice"]["balance"] == 5 * ETHER - FAILED_FEE["paid"] < 5 * ETHER
assert FAILED["Alice"]["nonce"] == 1

if __name__ == "__main__":
    for name, st, r, fee in (("transfer", PAID, PAID_RECEIPT, PAID_FEE), ("ticket", FAILED, FAILED_RECEIPT, FAILED_FEE)):
        print(f"{name}: status {r['status']}, gas used {r['gas_used']}, fee {ether(fee['paid'])} ether")
        for who, a in st.items():
            print(f"  {who}: {ether(a['balance'])} ether, nonce {a['nonce']}")
