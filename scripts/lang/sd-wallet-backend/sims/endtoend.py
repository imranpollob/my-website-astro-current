"""Many random runs with reorgs: what the screen shows always matches the canonical chain."""
import random

from _wallet import FINAL_DEPTH, START, Cache, Chain, Indexer, Notifier

RUNS, STEPS = 300, 60
rng = random.Random(7)
PEOPLE = ["alice", "bob", "mallory"]
next_id = 0


def random_txs():
    global next_id
    out = []
    for _ in range(rng.randrange(0, 3)):
        src, dst = rng.sample(PEOPLE, 2)
        next_id += 1
        out.append((f"x{next_id}", src, dst, rng.randrange(1, 4)))
    return out


def true_balance(chain, who, upto):
    bal = START[who]
    for b in chain.blocks[:upto + 1]:
        for _, s, d, a in b.txs:
            bal += a * (d == who) - a * (s == who)
    return bal


screens = mixed_wrong = pinned_wrong = 0
pending_alerts = pending_vanished = finals = false_finals = reorgs = 0

for run in range(RUNS):
    chain = Chain()
    ix, cache = Indexer(chain), Cache()
    early, late = Notifier({"alice": "pending"}), Notifier({"alice": "final"})
    for step in range(STEPS):
        if step > 5 and rng.random() < 0.12:
            depth = rng.choice([1, 1, 2])
            old = [t for b in chain.blocks[-depth:] for t in b.txs]
            # some payments return in the new branch, the others are gone
            back = [t for t in old if rng.random() < 0.5]
            chain.reorg(depth, [back] + [random_txs() for _ in range(depth)], f"r{run}-{step}")
            reorgs += 1
        else:
            chain.add(random_txs(), f"{run}")
        # the indexer can trail the node by up to two blocks
        lag = rng.choice([0, 0, 0, 1, 2])
        target = max(len(ix.blocks) - 1, len(chain.blocks) - 1 - lag)
        ix.sync(chain, min(target, len(chain.blocks) - 1))
        early.check(ix, chain.finalized.number)
        late.check(ix, chain.finalized.number)

        screens += 1
        at = ix.head
        pinned = cache.balance(chain, "alice", at.hash)
        assert pinned == ix.history_balance("alice") == true_balance(chain, "alice", at.number - 100)
        pinned_wrong += pinned != ix.history_balance("alice")
        mixed = chain.balance("alice", chain.head.hash)  # balance from the node's head, history from the indexer
        mixed_wrong += mixed != ix.history_balance("alice")
        # the final view shown to the user
        fin = chain.finalized
        assert cache.balance(chain, "alice", fin.hash) == true_balance(chain, "alice", fin.number - 100)

    # settle the chain and check the alerts
    for _ in range(FINAL_DEPTH + 1):
        chain.add([])
        ix.sync(chain)
        early.check(ix, chain.finalized.number)
        late.check(ix, chain.finalized.number)
    canonical = {t[0] for b in chain.blocks for t in b.txs if t[2] == "alice"}
    sent_final = [t for t, _, _ in late.sent]
    sent_pending = [t for t, _, _ in early.sent]
    assert len(sent_final) == len(set(sent_final)) and len(sent_pending) == len(set(sent_pending))  # once each
    false_finals += sum(t not in canonical for t in sent_final)
    assert set(sent_final) <= canonical  # no final-choice alert for a removed payment
    assert all(t in sent_final for t in canonical if ix.rows[t][0] <= chain.finalized.number)
    finals += len(sent_final)
    pending_alerts += len(sent_pending)
    pending_vanished += sum(t not in canonical for t in sent_pending)

assert pinned_wrong == 0 and mixed_wrong > 0 and false_finals == 0 and pending_vanished > 0
print(f"runs {RUNS} reorgs {reorgs} screens {screens}")
print(f"mixed blocks: screens that disagree {mixed_wrong} one in {round(screens / mixed_wrong)}")
print(f"pinned block: screens that disagree {pinned_wrong}")
print(f"early alerts {pending_alerts} for removed payments {pending_vanished}")
print(f"final-choice alerts {finals} for removed payments {false_finals}")
