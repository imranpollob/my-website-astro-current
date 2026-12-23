"""Five bots send a liquidation for the same loan. The block builder puts the highest payer first."""
from _market import *

tips = {"bot A": 40, "bot B": 90, "bot C": 25, "bot D": 70, "bot E": 55}     # dollars, made up
eth, debt = ALICE_ETH, ALICE_DEBT
results = {}
for bot, tip in sorted(tips.items(), key=lambda kv: -kv[1]):
    try:
        eth, debt, _ = liquidate(eth, debt, DROP_PRICE, ALICE_DEBT // 2)
        results[bot] = "lands"
    except Reverted:
        results[bot] = "reverts"
for bot in sorted(results):
    print(f"{bot} tip {tips[bot]} {results[bot]}")
assert results["bot B"] == "lands" and list(results.values()).count("reverts") == 4
assert health(eth, debt, DROP_PRICE) > 1
print(f"health after the first {float(health(eth, debt, DROP_PRICE)):.2f}, so the other four revert")
public = (len(tips) - 1) * GAS
print(f"public send: losers pay gas, {public // 100} dollars in all")
print("private relay that drops reverting transactions: losers pay 0")
assert public == 120_00
