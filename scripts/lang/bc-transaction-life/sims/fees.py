"""The fee of one plain transfer, checked against the two worked examples on ethereum.org."""
from _tx import ETHER, GWEI, TRANSFER_GAS, ether, gwei, settle

# ethereum.org gas page: base fee 10 gwei, tip 2 gwei
alice = {"max_fee": 15 * GWEI, "tip": 2 * GWEI}
s = settle(alice, 10 * GWEI, TRANSFER_GAS)
assert s == {"paid": 252_000 * GWEI, "burned": 210_000 * GWEI, "tip": 42_000 * GWEI}
assert s["paid"] == s["burned"] + s["tip"]

# ethereum.org transactions page: base fee 190 gwei, tip 10 gwei, 0.0042 ether
t = settle({"max_fee": 300 * GWEI, "tip": 10 * GWEI}, 190 * GWEI, TRANSFER_GAS)
assert t["paid"] == 4_200_000 * GWEI == 42 * ETHER // 10_000

# she never pays more than her max fee per gas, even when the tip asks for more
squeezed = settle({"max_fee": 11 * GWEI, "tip": 4 * GWEI}, 10 * GWEI, TRANSFER_GAS)
assert squeezed["paid"] == TRANSFER_GAS * 11 * GWEI

print(f"base 10 gwei + tip 2 gwei, max 15 gwei, {TRANSFER_GAS} gas")
print(f"paid {gwei(s['paid'])} gwei = {ether(s['paid'])} ether")
print(f"burned {gwei(s['burned'])} gwei, tip {gwei(s['tip'])} gwei")
