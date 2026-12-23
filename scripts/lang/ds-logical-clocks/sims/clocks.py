"""Many random runs: what the two kinds of clock promise, checked against a graph search."""
import random

from _causal import Event, concurrent, before, happens_before, lamport, vector

SERVERS = ["S1", "S2", "S3"]
RUNS, EVENTS = 1000, 12


def random_run(rng):
    run, flying = [], []
    for i in range(EVENTS):
        s = rng.choice(SERVERS)
        r = rng.random()
        ready = [m for m in flying if m[1] == s]
        if ready and r < 0.6:
            m = rng.choice(ready)                      # messages may arrive out of order
            flying.remove(m)
            run.append(Event(s, "recv", f"e{i}", m[0]))
        elif r < 0.75:
            run.append(Event(s, "send", f"e{i}"))
            flying.append((f"e{i}", rng.choice([x for x in SERVERS if x != s])))
        else:
            run.append(Event(s, "step", f"e{i}"))
    return run


rng = random.Random(7)
pairs = caused = unrelated = unrelated_ordered = 0
for _ in range(RUNS):
    run = random_run(rng)
    L, V, H = lamport(run), vector(run, SERVERS), happens_before(run)
    for i, a in enumerate(run):
        for b in run[i + 1:]:
            x, y = a.label, b.label
            pairs += 1
            ab, ba = y in H[x], x in H[y]
            assert not ba                               # a run is listed in a possible order
            if ab:
                caused += 1
                assert L[x] < L[y]                      # Lamport's clock condition
            else:
                unrelated += 1
                if L[x] != L[y]:
                    unrelated_ordered += 1              # numbers differ, yet no cause
            # vector clocks: exactly the happens-before pairs, both ways round
            assert before(V[x], V[y]) == ab and before(V[y], V[x]) == ba
            assert concurrent(V[x], V[y]) == (not ab and not ba)

assert unrelated_ordered > 0

if __name__ == "__main__":
    print(f"{RUNS} runs, {pairs} pairs: {caused} causal, {unrelated} concurrent")
    print(f"concurrent pairs with different Lamport numbers: {unrelated_ordered}")
