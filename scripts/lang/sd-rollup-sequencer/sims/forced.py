"""Toy inbox on the main chain, and what happens to a tick that is never posted.
Times are in hours. The window is the Arbitrum One maximum and the OP Stack default."""
from _facts import ARB_MAX_HOURS, OP_WINDOW_HOURS


def included_at(sent, window, sequencer_includes_at=None):
    """When a message left in the inbox enters the rollup."""
    deadline = sent + window
    if sequencer_includes_at is None:       # ignored all along
        return deadline
    return min(deadline, sequencer_includes_at)


assert included_at(0, ARB_MAX_HOURS) == 24          # "after at most a day"
assert included_at(0, OP_WINDOW_HOURS) == 12        # "within twelve hours"
assert included_at(0, OP_WINDOW_HOURS, 0.25) == 0.25
print(f"ignored forever: in after {ARB_MAX_HOURS} h at most on Arbitrum One, {OP_WINDOW_HOURS} h default on OP Stack")


def canonical(soft_blocks, posted, forced):
    """Only posted blocks count. Forced messages go ahead of anything not yet posted."""
    return [b for b in soft_blocks if b in posted] + forced


soft = ["b1", "b2 alice", "b3"]
chain = canonical(soft, {"b1"}, ["forced"])
assert "b2 alice" in soft and "b2 alice" not in chain      # she had a tick, the chain does not have it
assert canonical(soft, set(soft), [])[1] == "b2 alice"     # once posted, it stays in order
print("tick given for " + ", ".join(soft))
print("chain after window: " + ", ".join(chain))
