"""Bisection: the rounds needed to pin one wrong step, on 1024 steps and on 8."""
import random

from _trace import bisect, judge, trace


def game(n, wrong_at, rounds_wanted):
    mallory, bob = trace(n, wrong_at), trace(n)
    lo, hi, rounds = bisect(mallory, bob)
    assert len(rounds) == rounds_wanted
    assert hi == wrong_at and lo == wrong_at - 1, "the isolated step is the wrong one"
    assert mallory[lo] == bob[lo] and mallory[hi] != bob[hi]
    _, mallory_right, bob_right = judge(lo, hi, mallory, bob)
    assert bob_right and not mallory_right
    return lo, hi, rounds, mallory, bob


# every possible wrong step needs the same number of rounds, and the liar always loses
for n, want in ((8, 3), (1024, 10)):
    for k in range(1, n + 1):
        game(n, k, want)
    print(f"all_positions n {n} rounds {want} liar_loses yes")

# the other way round: an honest asserter beats a lying challenger
for k in range(1, 1025):
    honest, liar = trace(1024), trace(1024, k)
    lo, hi, _ = bisect(honest, liar)
    _, honest_right, liar_right = judge(lo, hi, honest, liar)
    assert honest_right and not liar_right
print("honest_asserter_wins yes")

for n, k in ((8, 6), (1024, random.Random(7).randrange(1, 1025))):
    lo, hi, rounds, mallory, bob = game(n, k, {8: 3, 1024: 10}[n])
    print(f"game n {n} wrong_step {k}")
    for r, (a, b, mid, agree) in enumerate(rounds, 1):
        print(f"round n {n} {r} range {a} {b} mid {mid} mallory {mallory[mid].hex()[:4]} bob {bob[mid].hex()[:4]} "
              f"{'agree' if agree else 'differ'}")
    truth, _, _ = judge(lo, hi, mallory, bob)
    print(f"one_step n {n} from {lo} to {hi} agreed {mallory[lo].hex()[:4]} layer_one {truth.hex()[:4]} "
          f"mallory {mallory[hi].hex()[:4]} bob {bob[hi].hex()[:4]} steps_run_on_layer_one 1")
    print(f"ends n {n} mallory {mallory[n].hex()[:4]} bob {bob[n].hex()[:4]} start {mallory[0].hex()[:4]}")
