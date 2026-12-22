"""Three toy miners hash side by side; who finds each block? Real double SHA-256, an easy target."""
import random

from _pow import dsha, passes, toy_target

POWER = {"Alice": 5, "Bob": 3, "Carol": 2}  # hashes each makes per tick
BLOCKS = 1000
target = toy_target(8)
rng = random.Random(7)
winners, prev = [], dsha(b"start")
nonces = dict.fromkeys(POWER, 0)
while len(winners) < BLOCKS:
    turns = [name for name, n in POWER.items() for _ in range(n)]
    rng.shuffle(turns)  # nobody always goes first
    for name in turns:
        nonces[name] += 1
        h = dsha(prev + name.encode() + nonces[name].to_bytes(8, "little"))
        if passes(h, target):
            winners.append(name)
            prev = h
            break
print("first " + " ".join(n[0] for n in winners[:30]))
for name, n in POWER.items():
    got = winners.count(name)
    assert abs(got / BLOCKS - n / 10) < 0.04
    print(f"{name} power {n * 10} blocks {got}")
print(f"total {BLOCKS}")
