"""The node and the exchange after the same power cut. The node writes without waiting for the
disk, so it comes back a few blocks behind and runs them again from its peers. The exchange's
only copy of an answered request is in its own database."""
import hashlib

START, HEAD, EVERY = 896, 903, 4          # the node's writes reach the disk every EVERY blocks


def block(n):
    return f"block {n}".encode()


def execute(state, n):
    return hashlib.sha256(state + block(n)).digest()


chain = {n: block(n) for n in range(START + 1, HEAD + 1)}       # what peers hold
memory = disk = b"genesis"
disk_head = START
reference = b"genesis"
for n in sorted(chain):
    reference = execute(reference, n)
    memory = execute(memory, n)
    if (n - START) % EVERY == 0:
        disk, disk_head = memory, n
reported = HEAD
memory, head = disk, disk_head            # power cut: memory is gone
print(f"node reported {reported}, restarted at {head}, behind by {reported - head}")
assert head == 900 and reported == 903

reran = []
for n in range(head + 1, reported + 1):
    memory = execute(memory, n)
    reran.append(n)
print("ran again: " + " ".join(map(str, reran)))
assert memory == reference and reran == [901, 902, 903]
print("state matches a node that never crashed")

AMOUNT = 30
REQUEST = f"alice withdraws {AMOUNT}"
print(f"request: {REQUEST}")
for name, flush_first in (("relaxed", False), ("strict", True)):
    mem, dsk = [], []
    mem.append(REQUEST)
    if flush_first:
        dsk += mem
    answer = "recorded"
    mem = list(dsk)                       # power cut
    there = REQUEST in mem
    print(f"exchange {name}: answered {answer}, record after restart: {'there' if there else 'gone'}")
    assert there == flush_first
