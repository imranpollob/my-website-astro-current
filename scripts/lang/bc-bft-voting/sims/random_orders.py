"""Random message orders and random timeouts, with Mallory's V2 telling each validator
whatever it likes. No two honest validators may commit different blocks. The same runs
with the lock rule switched off must produce at least one split, so the check has teeth."""
import random

from _tm import NAMES, NIL, Net, proposer

HONEST = ["V1", "V3", "V4"]
RUNS = 6000


def mallory(net, rnd, rng):
    for d in HONEST:
        if proposer(rnd) == "V2" and rng.random() < 0.9:
            net.lie(d, "proposal", rnd, rng.choice("AB"))
        for kind in ("prevote", "precommit"):
            pick = rng.choice(["A", "B", "C", NIL, None])
            if pick:
                net.lie(d, kind, rnd, pick)


def run(seed, locking):
    rng = random.Random(seed)
    net = Net(liars=["V2"], locking=locking)
    net.start()
    lied, fired = -1, set()
    for _ in range(600):
        top = min(max(n.round for n in net.nodes.values()), 7)
        while lied < top:
            lied += 1
            mallory(net, lied, rng)
        timers = [(v, k, r) for v, n in sorted(net.nodes.items()) for k, r in n.timers
                  if r == n.round and n.decision is None and (v, k, r) not in fired]
        if timers and (not net.pool or rng.random() < 0.08):
            t = rng.choice(timers)
            fired.add(t)
            net.nodes[t[0]].timeout(t[1], t[2])
        elif net.pool:
            src, dst, msg = net.pool.pop(rng.randrange(len(net.pool)))
            net.nodes[dst].receive(src, msg)
        else:
            break
    return net


if __name__ == "__main__":
    for locking in (True, False):
        committed = all_three = refused = later = splits = 0
        for seed in range(RUNS):
            net = run(seed, locking)
            got = [n for n in net.nodes.values() if n.decision is not None]
            values = {n.decision for n in got}
            committed += bool(got)
            all_three += len(got) == 3
            later += any(n.decided_round > 0 for n in got)
            refused += any(n.refused and n.locked for n in net.nodes.values())
            splits += len(values) > 1
        name = "with the lock" if locking else "lock switched off"
        print(f"{name}: runs {RUNS} | some commit {committed} | all honest commit {all_three} | "
              f"commit after round 0 {later} | a locked validator said no {refused} | splits {splits}")
        if locking:
            assert splits == 0 and committed > RUNS // 4 and refused > 0 and later > 0
        else:
            assert splits > 0
