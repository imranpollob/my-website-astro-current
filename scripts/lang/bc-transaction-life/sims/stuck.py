"""A stuck transaction: full blocks lift the base fee above its max fee. Then it is replaced."""
from _tx import GWEI, eligible, gwei, next_base_fee, replaces

LIMIT = 60_000_000
BASES = [10 * GWEI]
for _ in range(3):                                   # three full blocks of other people's payments
    BASES.append(next_base_fee(BASES[-1], LIMIT, LIMIT))
OLD = {"nonce": 0, "max_fee": 11 * GWEI, "tip": 2 * GWEI}
assert eligible(OLD, BASES[0])                       # fine when signed
assert not any(eligible(OLD, b) for b in BASES[1:])  # stuck afterwards

NEW = {"nonce": 0, "max_fee": 20 * GWEI, "tip": 3 * GWEI}
MINIMUM = {"nonce": 0, "max_fee": OLD["max_fee"] * 110 // 100, "tip": OLD["tip"] * 110 // 100}
assert replaces(OLD, MINIMUM) and replaces(OLD, NEW)
assert not replaces(OLD, {"nonce": 0, "max_fee": 11 * GWEI, "tip": 9 * GWEI})   # tip only
assert not replaces(OLD, {"nonce": 0, "max_fee": 90 * GWEI, "tip": 2 * GWEI})   # max fee only
assert not replaces(OLD, {"nonce": 0, "max_fee": 12 * GWEI, "tip": int(2.19 * GWEI)})  # under 10%
assert eligible(NEW, BASES[-1])

# one nonce, one winner: once either of the two is run, the account expects nonce 1
account_nonce = 0
ran = []
for tx in (NEW, OLD):
    if tx["nonce"] == account_nonce:
        ran.append(tx)
        account_nonce += 1
assert ran == [NEW]

if __name__ == "__main__":
    print("base fee:", ", ".join(gwei(b) for b in BASES), "gwei")
    print(f"old: max {gwei(OLD['max_fee'])}, tip {gwei(OLD['tip'])}")
    print(f"geth minimum replacement: max {gwei(MINIMUM['max_fee'])}, tip {gwei(MINIMUM['tip'])}")
    print(f"new: max {gwei(NEW['max_fee'])}, tip {gwei(NEW['tip'])}")
