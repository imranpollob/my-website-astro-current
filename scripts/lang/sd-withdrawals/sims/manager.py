"""A nonce manager under random fee spikes, lost messages, client retries and crashes.
Asserts: each withdrawal gets one nonce; nonces run once each, in order, with no gap; at most one of a
withdrawal's transactions is included, and in the end every withdrawal is paid exactly once."""
import random

from _chain import Chain, Tx

RUNS, WITHDRAWALS = 500, 20


def run(seed, replace=True, horizon=400):
    rng = random.Random(seed)
    chain = Chain(0)
    records = {}            # idempotency key -> record
    next_nonce = 0
    base = 10
    dup_requests = crashes = resends = replaced = 0
    longest = waited = 0
    todo = [f"w{i:02d}" for i in range(WITHDRAWALS)]

    def send(tx):
        r = rng.random()
        if r < 0.08:
            return          # the request is lost
        chain.submit(tx)    # the node has it; whether we hear the reply does not matter

    for block in range(horizon):
        base = rng.randint(25, 60) if rng.random() < 0.10 else max(8, base - base // 8)
        for _ in range(rng.randint(0, 3)):
            if not todo:
                break
            key = todo.pop(0)
            for _ in range(2 if rng.random() < 0.15 else 1):     # Alice's app retries the request
                if key in records:
                    dup_requests += 1
                    continue
                fee = base + rng.randint(1, 4)
                tx = Tx(next_nonce, key, 1, fee, 1)
                records[key] = {"nonce": next_nonce, "sent": [tx], "age": 0}
                next_nonce += 1                                  # saved with the record, one step
                if rng.random() < 0.05:
                    crashes += 1                                 # crash between save and send
                else:
                    send(tx)
        for key in sorted(records):                              # the watcher
            rec = records[key]
            if rec["nonce"] < chain.next_nonce:
                continue
            rec["age"] += 1
            tx = rec["sent"][-1]
            if chain.pool.get(tx.nonce) != tx:
                resends += 1
                send(tx)                                         # same bytes again
            elif replace and rec["age"] > 2 and tx.max_fee < base:
                new = Tx(tx.nonce, key, 1, max(base * 2, tx.max_fee * 2), tx.tip * 2)
                rec["sent"].append(new)                          # keep every version
                replaced += 1
                send(new)
        chain.mine(base)
        line = sum(r["nonce"] >= chain.next_nonce for r in records.values())    # still waiting
        longest, waited = max(longest, line), waited + line
        if not todo and chain.next_nonce == next_nonce:
            break

    assert len({r["nonce"] for r in records.values()}) == len(records)
    assert [t.nonce for _, t in chain.included] == list(range(chain.next_nonce))
    for key, rec in records.items():
        inc = [t for _, t in chain.included if t.wid == key]
        assert len(inc) <= 1 and all(t in rec["sent"] and t.nonce == rec["nonce"] for t in inc)
    done = chain.next_nonce == WITHDRAWALS
    return done, longest, dup_requests, crashes, resends, replaced, waited


tot = [0] * 7
for s in range(RUNS):
    for i, v in enumerate(run(s)):
        tot[i] = max(tot[i], v) if i == 1 else tot[i] + v
done, longest, dups, crashes, resends, replaced, _ = tot
assert done == RUNS and dups > 0 and crashes > 0 and resends > 0 and replaced > 0
print(f"runs {RUNS} of {WITHDRAWALS} withdrawals: all paid exactly once in {done}")
print(f"client retries {dups}, crashes {crashes}, resends {resends}, replacements {replaced}")

a = sum(run(s)[6] for s in range(RUNS))
b = sum(run(s, replace=False)[6] for s in range(RUNS))
assert a < b
print(f"withdrawal-blocks spent waiting: with replacement {a}, without {b}")
