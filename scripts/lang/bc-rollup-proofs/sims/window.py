"""A false root, a challenge window, and whether anyone speaks up.

Balances are the toy rollup of Part 22 after its batch. The window length in the toy is in days.
Arbitrum One's dispute window comes from its chain parameters page: 45818 layer one blocks.
"""
import hashlib


def sha(b):
    return hashlib.sha256(b).digest()


assert sha(b"abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

NAMES = ("Alice", "Bob", "Carol", "Mallory")


def root(state):
    level = [sha(b"\x00" + f"{n}:{state[n]}".encode()) for n in NAMES]
    while len(level) > 1:
        level = [sha(b"\x01" + level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]


honest = {"Alice": 3, "Bob": 1, "Carol": 5, "Mallory": 1}
false = {"Alice": 0, "Bob": 0, "Carol": 0, "Mallory": 10}
assert sum(honest.values()) == sum(false.values()) == 10
assert root(honest).hex()[:4] == "2ffa", "same root as Part 22"
assert root(false) != root(honest)
# the batch of Part 22, replayed from the deposits, gives the honest balances
deposits = {"Alice": 4, "Bob": 3, "Carol": 2, "Mallory": 1}
batch = [("Alice", "Bob", 2), ("Bob", "Carol", 4), ("Carol", "Alice", 1)]
state = dict(deposits)
for who, to, amount in batch:
    assert state[who] >= amount > 0
    state[who] -= amount
    state[to] += amount
    print(f"payment {who} {to} {amount}")
assert state == honest

for name, state in (("honest", honest), ("false", false)):
    print(f"{name} " + " ".join(f"{n} {state[n]}" for n in NAMES) + f" root {root(state).hex()[:4]}")


def settle(posted, truth, watcher_day, window):
    """An optimistic contract: the claim stands unless someone objects in time."""
    if watcher_day is not None and watcher_day < window and posted != truth:
        return "deleted"
    return "final"


WINDOW = 7  # the toy's window, in days
assert settle(root(false), root(honest), 2, WINDOW) == "deleted"
assert settle(root(false), root(honest), None, WINDOW) == "final", "nobody watching: the lie stands"
assert settle(root(false), root(honest), 9, WINDOW) == "final", "too late is the same as never"
assert settle(root(honest), root(honest), None, WINDOW) == "final"
print(f"toy window {WINDOW} challenged_day 2 false deleted unchallenged false final late_day 9 false final")

# a toy bond: the liar loses it, part goes to the challenger and part is burned
BOND, REWARD = 10, 5
BURNED = BOND - REWARD
assert 0 < REWARD < BOND and BURNED > 0
print(f"toy bond {BOND} to_challenger {REWARD} burned {BURNED}")

BLOCKS, SECONDS = 45818, 12
days = BLOCKS * SECONDS / 86400
assert round(days, 1) == 6.4
print(f"arbitrum blocks {BLOCKS} seconds_per_block {SECONDS} days {days:.2f}")
