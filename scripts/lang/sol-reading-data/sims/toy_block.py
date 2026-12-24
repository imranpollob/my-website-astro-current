"""A toy block, in the shape of the real one, for the Alice and Bob story."""
from _deposits import UNIT, USDC, balances, changes, deposits, keys, load, usdc

ALICE_ATA, BOB_ATA, CAROL_ATA = "AliceUSDC", "BobUSDC", "SenderUSDC"
FEE = 5000


def bal(index, amount):
    return {"accountIndex": index, "mint": USDC, "uiTokenAmount": {"amount": str(amount * UNIT), "decimals": 6}}


def tx(sig, accounts, pre, post, err=None, instruction=None, payer=1_000_000):
    return {
        "transaction": {"signatures": [sig], "accountKeys": [{"pubkey": a, "source": "transaction"} for a in accounts]},
        "meta": {"err": err, "fee": FEE, "preBalances": [payer], "postBalances": [payer - FEE],
                 "preTokenBalances": [bal(i, a) for i, a in pre], "postTokenBalances": [bal(i, a) for i, a in post]},
        "instruction": instruction,  # toy only: what the sender asked for
    }


block = {"transactions": [
    # Alice deposits 40 into her existing token account
    tx("sigAlice", ["AliceWallet", "AliceOwnUSDC", ALICE_ATA], [(1, 100), (2, 100)], [(1, 60), (2, 140)],
       instruction=("transfer", ALICE_ATA, 40)),
    # Bob tries to send 25 but holds 10
    tx("sigBobFail", ["BobWallet", "BobOwnUSDC", BOB_ATA], [(1, 10)], [(1, 10)],
       err={"InstructionError": [0, {"Custom": 1}]}, instruction=("transfer", BOB_ATA, 25)),
    # Bob's first deposit of 20 creates his deposit token account
    tx("sigBobNew", ["SenderWallet", CAROL_ATA, BOB_ATA], [(1, 50)], [(1, 30), (2, 20)],
       instruction=("create and transfer", BOB_ATA, 20)),
]}
watched = {ALICE_ATA, BOB_ATA}

good = deposits(block, watched)
assert good == [("sigAlice", ALICE_ATA, 40 * UNIT), ("sigBobNew", BOB_ATA, 20 * UNIT)]
for sig, account, amount in good:
    print("credit", sig, account, usdc(amount))

# a token with a 1 percent transfer fee: the sender is debited more than arrives
FEE_MINT, FEE_PERCENT, SENT = "FeeToken", 1, 100


def fee_bal(index, amount):
    return {"accountIndex": index, "mint": FEE_MINT, "uiTokenAmount": {"amount": str(amount * UNIT), "decimals": 6}}


withheld = SENT * FEE_PERCENT // 100
fee_tx = tx("sigFee", ["SenderWallet", "SenderFee", "DepositFee"], [], [])
fee_tx["meta"]["preTokenBalances"] = [fee_bal(1, SENT)]
fee_tx["meta"]["postTokenBalances"] = [fee_bal(1, 0), fee_bal(2, SENT - withheld)]
ARRIVED = deposits({"transactions": [fee_tx]}, {"DepositFee"}, FEE_MINT)[0][2] // UNIT
assert changes(fee_tx, FEE_MINT) == {"SenderFee": -SENT * UNIT, "DepositFee": ARRIVED * UNIT}
assert (SENT, ARRIVED) == (100, 99)
print("fee_token_sent", SENT, "arrived", ARRIVED)

# wrong: trust the instruction, ignore the error
believed = [t["instruction"] for t in block["transactions"] if t["instruction"][1] in watched]
phantom = sum(a for _, _, a in believed) * UNIT - sum(a for _, _, a in good)
print("instruction_reader_credits_extra", usdc(phantom))
assert phantom == 25 * UNIT


# wrong: need both a before and an after entry
def both_only(block, watched):
    found = []
    for t in block["transactions"]:
        if t["meta"]["err"] is None:
            pre, post, k = balances(t, "pre"), balances(t, "post"), keys(t)
            found += [(k[i], post[i] - pre[i]) for i in post if i in pre and k[i] in watched and post[i] > pre[i]]
    return found


missed = len(good) - len(both_only(block, watched))
print("before_and_after_reader_misses", missed)
assert both_only(block, watched) == [(ALICE_ATA, 40 * UNIT)]

failed = block["transactions"][1]
assert changes(failed) == {"BobOwnUSDC": 0}
assert failed["meta"]["preBalances"][0] - failed["meta"]["postBalances"][0] == FEE
print("failed_fee_lamports", FEE)

# the lookup-table case, on the real block: keys listed in the message stop short of the position
_, real = load()
for t in real["transactions"]:
    static = [k["pubkey"] for k in t["transaction"]["accountKeys"] if k["source"] == "transaction"]
    for i in balances(t, "post"):
        if i >= len(static):
            try:
                static[i]
                raise AssertionError("should be out of range")
            except IndexError:
                print("static_list_lookup_of_position", i, "fails_with", len(static), "keys")
