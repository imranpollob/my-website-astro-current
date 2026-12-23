"""Toy: the shop's charge call loses replies at random. A new key per try versus one key per payment."""
import random

PAYMENTS = 2000
LOSS = 0.1          # made-up chance that a request or a reply is lost
rng = random.Random(7)


def run(one_key):
    saved = {}      # the processor's saved answers, by key
    holds = [0] * PAYMENTS
    fresh = 0
    for pay in range(PAYMENTS):
        while True:
            if one_key:
                key = f"pay{pay}"
            else:
                fresh += 1
                key = f"try{fresh}"
            if rng.random() < LOSS:          # request lost: the processor saw nothing
                continue
            if key not in saved:
                saved[key] = "approved"
                holds[pay] += 1
            if rng.random() < LOSS:          # reply lost: the shop only sees a timeout
                continue
            break
    return holds


new_key = run(False)
same_key = run(True)
twice = sum(h > 1 for h in new_key)
assert twice > 0
assert all(h == 1 for h in same_key), "one key per payment must give exactly one hold each"
print(f"payments {PAYMENTS}, loss {int(LOSS * 100)} percent each way")
print(f"new key each try: held more than once {twice}")
print(f"one key per payment: holds {sum(same_key)}, held more than once {sum(h > 1 for h in same_key)}")
