"""A thousand withdrawals on a lossy toy network, under four retry habits.

Network (made up for the toy): one send in five is lost; most others arrive in one to three blocks,
one in ten is stuck for 20 to 220 blocks. One reply in ten to the sender is lost.
"""
import random

from _toy import Chain, toy_hash, withdrawal

N = 1000
TIMEOUT = 50  # blocks the sender waits before giving up on an attempt
RESEND = 10  # blocks between copies of the same bytes


def run(habit, seed):
    rng = random.Random(seed)
    chain = Chain(1000)
    inflight = []  # (arrival height, tx)
    attempts = []  # (tx, last valid, sent at, reply lost)
    late_rejected = 0
    done = False

    def send(tx):
        if rng.random() < 0.2:
            return
        delay = rng.randint(20, 220) if rng.random() < 0.1 else rng.randint(1, 3)
        inflight.append((chain.height + delay, tx))

    def sign():
        blockhash, last_valid = chain.latest()
        tx = withdrawal(blockhash)
        attempts.append((tx, last_valid, chain.height, rng.random() < 0.1))
        send(tx)

    sign()
    while True:
        chain.new_block()
        arrived = [t for at, t in inflight if at <= chain.height]
        inflight[:] = [(at, t) for at, t in inflight if at > chain.height]
        for t in arrived:
            if chain.submit(t) == "BlockhashNotFound":
                late_rejected += 1
        if done:
            if not inflight:
                break
            continue
        tx, last_valid, sent_at, reply_lost = attempts[-1]
        age = chain.height - sent_at
        # A reply ("your transaction landed") reaches the sender unless it is lost.
        if not reply_lost and any(chain.status(t.signatures[0], True) for t, *_ in attempts):
            done = True
        elif habit == "rebuild on timeout":
            if age >= TIMEOUT:
                sign()
        elif habit == "look before expiry":
            if age >= TIMEOUT:
                if chain.status(tx.signatures[0], True):
                    done = True
                else:
                    sign()
        elif habit == "wait, do not look":
            if chain.height > last_valid:
                sign()
            elif age % RESEND == 0:
                send(tx)
        elif habit == "wait, then look":
            if chain.height > last_valid:
                if chain.status(tx.signatures[0], True):
                    done = True
                else:
                    sign()
            elif age % RESEND == 0:
                send(tx)
        else:
            raise ValueError(habit)
    return len(chain.landed), late_rejected


HABITS = ["rebuild on timeout", "look before expiry", "wait, do not look", "wait, then look"]
for habit in HABITS:
    paid = [run(habit, seed) for seed in range(N)]
    twice = sum(1 for n, _ in paid if n > 1)
    never = sum(1 for n, _ in paid if n == 0)
    late = sum(k for _, k in paid)
    assert never == 0
    if habit == "wait, then look":
        assert twice == 0 and all(n == 1 for n, _ in paid) and late > 0
    else:
        assert twice > 0
    print(f"{habit}: paid twice or more {twice} of {N}, never {never}")
