"""A toy eclipse: the victim node only hears what its peers pass on.

Honest peers hold the longer valid chain; Mallory's peers hand out an old, shorter view.
Every block is checked; Mallory's rule-breaking block is refused whoever sends it.
"""
from _node import BLOCK, START, check_block, root

HONEST_HEIGHT, STALE_HEIGHT = 105, 102
FAKE_OK, FAKE_WHY = check_block(START, BLOCK, "0" * 64)


def view(peer_is_honest):
    """Height of the chain the victim ends on: the best valid chain any peer shows."""
    return max(HONEST_HEIGHT if h else STALE_HEIGHT for h in peer_is_honest)


ECLIPSED = view([False] * 4)
ONE_HONEST = view([False, False, False, True])

if __name__ == "__main__":
    assert ECLIPSED == STALE_HEIGHT and ONE_HONEST == HONEST_HEIGHT
    assert not FAKE_OK
    print("all peers Mallory: height", ECLIPSED)
    print("one honest peer: height", ONE_HONEST)
    print("Mallory's broken block accepted:", FAKE_OK, "-", FAKE_WHY)
