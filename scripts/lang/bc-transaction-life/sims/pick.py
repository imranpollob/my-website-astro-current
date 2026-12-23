"""A toy block producer: room for two transfers, highest effective tip first."""
from _tx import GWEI, effective_tip, eligible, gwei

BASE = 10 * GWEI
ROOM = 2
POOL = [
    {"who": "Alice", "max_fee": 15 * GWEI, "tip": 2 * GWEI},
    {"who": "Bob", "max_fee": 11 * GWEI, "tip": 4 * GWEI},
    {"who": "Carol", "max_fee": 30 * GWEI, "tip": 3 * GWEI},
    {"who": "Mallory", "max_fee": 9 * GWEI, "tip": 5 * GWEI},
]
ELIGIBLE = [t for t in POOL if eligible(t, BASE)]
RANKED = sorted(ELIGIBLE, key=lambda t: -effective_tip(t, BASE))
PICKED = [t["who"] for t in RANKED[:ROOM]]
TIPS = {t["who"]: effective_tip(t, BASE) for t in ELIGIBLE}

assert PICKED == ["Carol", "Alice"]
assert TIPS["Bob"] == GWEI                      # promised 4, his ceiling leaves 1
assert "Mallory" not in TIPS                    # biggest tip, max fee below the base fee
assert max(POOL, key=lambda t: t["tip"])["who"] == "Mallory"

if __name__ == "__main__":
    print(f"base fee {gwei(BASE)} gwei, room for {ROOM}")
    for t in POOL:
        e = gwei(TIPS[t["who"]]) if t["who"] in TIPS else "not allowed"
        print(f"{t['who']}: max {gwei(t['max_fee'])}, tip {gwei(t['tip'])}, earns the proposer {e}")
    print("picked:", ", ".join(PICKED))
