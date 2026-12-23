"""An indexer that needs longer for a block than the chain takes to make one. Toy model."""
from _facts import SLOT_SECONDS

PROCESS_SECONDS, SPAN = 15, 3600                    # made up: one hour, one block every slot


def at(t):
    head = t // SLOT_SECONDS
    done = min(head, t // PROCESS_SECONDS)
    return head, done, head - done


HEAD, DONE, LAG = at(SPAN)
LAG_MINUTES = LAG * SLOT_SECONDS // 60

assert (HEAD, DONE, LAG, LAG_MINUTES) == (300, 240, 60, 12)
assert all(at(t + 600)[2] > at(t)[2] for t in range(0, SPAN, 600))         # it only grows

if __name__ == "__main__":
    for t in range(0, SPAN + 1, 600):
        head, done, lag = at(t)
        print(f"minute {t // 60}: chain at block {head}, indexer at {done}, {lag} behind")
    print(f"after one hour: {LAG} blocks, about {LAG_MINUTES} minutes")
