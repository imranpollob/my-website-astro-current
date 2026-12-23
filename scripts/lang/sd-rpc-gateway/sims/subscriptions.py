"""Fan out of new heads. Client counts are made up.

The gateway holds one subscription to one node. A subscription lives and dies with
its connection and never replays the past, so after it moves to another node the
gateway fetches the blocks it missed by number.
"""
from _facts import SLOT_SECONDS

CLIENTS = 10_000
POLL_SECONDS = 1

polls_per_second = CLIENTS // POLL_SECONDS
polls_per_block = polls_per_second * SLOT_SECONDS
pushes_per_block = CLIENTS
assert polls_per_second == 10_000
assert polls_per_block == 120_000

FIRST_DEAD, BACK = 103, 105     # node A dies before block 103, node B's first head is 105
delivered, fetched = [], []
last = 100
for number in range(101, 107):
    if FIRST_DEAD <= number < BACK:
        continue                # nobody is subscribed while the gateway reconnects
    for missed in range(last + 1, number):
        fetched.append(missed)  # eth_getBlockByNumber
        delivered.append(missed)
    delivered.append(number)
    last = number
assert fetched == [103, 104]
assert delivered == [101, 102, 103, 104, 105, 106]

print(f"clients {CLIENTS}")
print(f"polls per second {polls_per_second}")
print(f"polls per block {polls_per_block}")
print(f"pushes per block {pushes_per_block}")
print("fetched " + " ".join(map(str, fetched)))
print("delivered " + " ".join(map(str, delivered)))
