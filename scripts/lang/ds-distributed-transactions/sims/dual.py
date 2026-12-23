"""Two writes with no shared commit: the exchange's database and the chain, with a crash between them."""
START, AMOUNT = 5, 4


def withdraw(first):
    """Returns (balance shown in the database, coins sent on chain) after one crash between the two writes."""
    balance, sent = START, 0
    if first == "save":
        balance -= AMOUNT          # the database commits
    else:
        sent += AMOUNT             # the chain takes the payment
    return balance, sent           # crash: the second write never happens


save_bal, save_sent = withdraw("save")
send_bal, send_sent = withdraw("send")
assert (save_bal, save_sent) == (1, 0)
assert (send_bal, send_sent) == (5, 4)
print(f"save first, then crash: balance {save_bal} sent {save_sent}")
print(f"send first, then crash: balance {send_bal} sent {send_sent}")
again = send_sent + (AMOUNT if send_bal >= AMOUNT else 0)
assert again == 8
print(f"she withdraws again: sent in total {again}")
