"""The base fee over a run of full and empty blocks, with EIP-1559's update rule."""
from _tx import GWEI, gwei, next_base_fee

LIMIT = 60_000_000        # only to reproduce the table on the ethereum.org gas page
HALF, FULL, EMPTY = LIMIT // 2, LIMIT, 0


def run(base, blocks):
    """Base fee of each block, then of the one after the last."""
    fees = [base]
    for used in blocks:
        fees.append(next_base_fee(fees[-1], used, LIMIT))
    return fees


# ethereum.org table: block 1 half full, blocks 2 to 8 full, starting at 0.1 gwei
table = run(GWEI // 10, [HALF] + [FULL] * 7)
assert [round(f / GWEI, 4) for f in table[:8]] == [0.1, 0.1, 0.1125, 0.1266, 0.1424, 0.1602, 0.1802, 0.2027]
assert round(table[8] / GWEI, 4) == 0.2281    # the page: at most 0.2281 gwei next

# the run the card shows: three full, one half full, three empty
BLOCKS = [FULL, FULL, FULL, HALF, EMPTY, EMPTY, EMPTY]
FEES = run(10 * GWEI, BLOCKS)
assert FEES[1] == FEES[0] * 9 // 8                    # full: up one eighth
assert FEES[4] == FEES[3]                             # half full: unchanged
assert FEES[5] == FEES[4] - FEES[4] // 8              # empty: down one eighth
for a, b in zip(FEES, FEES[1:]):
    assert abs(b - a) <= a // 8                       # never more than one eighth
# one full block then one empty block does not return to the start
assert run(10 * GWEI, [FULL, EMPTY])[2] < 10 * GWEI

if __name__ == "__main__":
    for used, fee in zip(BLOCKS, FEES):
        print(f"block with base fee {gwei(fee)} gwei is {used * 100 // LIMIT}% of the limit")
    print(f"next base fee {gwei(FEES[-1])} gwei")
    print(f"full then empty from 10 gwei: {gwei(run(10 * GWEI, [FULL, EMPTY])[2])} gwei")
