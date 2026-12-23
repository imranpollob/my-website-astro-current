"""The cave: an honest prover always comes out on the called side; a faker passes one round in two."""
import random

SIDES = ("left", "right")


def rounds(rng):
    """One faker: (side walked in, side called) per round, until the first miss."""
    out = []
    while True:
        walked, called = rng.choice(SIDES), rng.choice(SIDES)
        out.append((walked, called))
        if walked != called:
            return out


# the honest prover opens the door when needed, so every call is met
rng = random.Random(7)
for _ in range(1000):
    walked, called = rng.choice(SIDES), rng.choice(SIDES)
    out_side = called  # through the door if walked != called
    assert out_side == called

# one faker's run, shown on the card: the first seed with two lucky rounds and then a miss
seed = next(s for s in range(1000) if len(rounds(random.Random(s))) == 3)
run = rounds(random.Random(seed))
for i, (walked, called) in enumerate(run, 1):
    print(f"round {i} walked {walked} called {called} {'pass' if walked == called else 'caught'}")
assert [w == c for w, c in run] == [True, True, False]

# many fakers: the share that survives n rounds is close to one in 2^n
rng = random.Random(7)
TRIALS = 200_000
lengths = [len(rounds(rng)) - 1 for _ in range(TRIALS)]  # rounds passed
for n in (1, 2, 3, 5, 10):
    share = sum(k >= n for k in lengths) / TRIALS
    assert abs(share - 0.5 ** n) < max(0.005, 0.5 ** n * 0.25), (n, share)
    print(f"survive {n} rounds: {share:.4f} expected {0.5 ** n:.4f}")

for n in (1, 2, 3, 5, 10, 20, 40):
    print(f"odds rounds {n} one_in {2 ** n}")
assert 2 ** 10 == 1024 and 1_000_000 < 2 ** 20 < 1_100_000
assert 2 ** 40 > 10 ** 12  # less than one in a million million, as the paper says

# the staged film: Mallory is filmed until five takes succeed, and the failures are cut out
rng = random.Random(1)
takes = []
while takes.count("pass") < 5:
    takes.append("pass" if rng.choice(SIDES) == rng.choice(SIDES) else "cut")
assert takes.count("pass") == 5 and takes[-1] == "pass" and "cut" in takes
print("takes", " ".join(takes))
