"""Toy bundler: what one cheap write can break, with and without the storage rule.

A toy: no gas metering and no real EVM. An operation's check is a list of the storage slots it
reads. Its check passes while every slot it reads still holds True. A slot is (contract, key).
"""
import random

WRITE_GAS = 5_000  # ERC-7562: the minimum state change that can invalidate an operation
MAX_VERIFICATION_GAS = 500_000  # ERC-7562 LIM-060: validation gas limits must be lower
MALLORY_OPS = 100
HONEST = ["Alice", "Bob"]


class Op:
    def __init__(self, sender, reads):
        self.sender, self.reads = sender, reads


def passes(op, state):
    return all(state.get(slot, True) for slot in op.reads)


def inside_fence(op):
    """The storage rule: the sender's own storage, or a slot elsewhere keyed by the sender."""
    return all(contract == op.sender or key == op.sender for contract, key in op.reads)


def mallory_ops(shared):
    ops = []
    for i in range(MALLORY_OPS):
        me = f"M{i}"
        ops.append(Op(me, [("Switch", "open")] if shared else [(me, "open")]))
    return ops


def honest_ops():
    # Own storage, and a slot in a token contract keyed by the sender.
    return [Op(name, [(name, "owner"), ("Token", name)]) for name in HONEST]


def run(ops, writes, fenced, flip_when):
    """flip_when: 'before-recheck' or 'after-recheck'. Returns a dict of what happened."""
    state = {}
    admitted = [op for op in ops if (not fenced or inside_fence(op)) and passes(op, state)]
    bundle = list(admitted)
    if flip_when == "before-recheck":
        for slot in writes:
            state[slot] = False
    bundle = [op for op in bundle if passes(op, state)]  # the bundler checks again
    if flip_when == "after-recheck":
        for slot in writes:
            state[slot] = False
    failed = [op for op in bundle if not passes(op, state)]
    landed = [] if failed else bundle  # one failed check reverts the whole bundle
    return dict(admitted=len(admitted), bundled=len(bundle), failed=len(failed),
                landed=len(landed), dropped=len(admitted) - len(bundle),
                honest_landed=sum(op.sender in HONEST for op in landed))


def main():
    rng = random.Random(7)
    ops = honest_ops() + mallory_ops(shared=True)
    rng.shuffle(ops)

    flip = [("Switch", "open")]
    open_late = run(ops, flip, fenced=False, flip_when="after-recheck")
    assert open_late["admitted"] == MALLORY_OPS + 2 and open_late["failed"] == MALLORY_OPS
    assert open_late["landed"] == 0 and open_late["honest_landed"] == 0

    open_early = run(ops, flip, fenced=False, flip_when="before-recheck")
    assert open_early["dropped"] == MALLORY_OPS and open_early["failed"] == 0
    assert open_early["honest_landed"] == 2

    fenced = run(ops, flip, fenced=True, flip_when="after-recheck")
    assert fenced["admitted"] == 2 and fenced["failed"] == 0 and fenced["honest_landed"] == 2

    # Mallory adapts: each account reads only itself. Now one write breaks one operation.
    own = honest_ops() + mallory_ops(shared=False)
    for k in (1, 7, MALLORY_OPS):
        got = run(own, [(f"M{i}", "open") for i in range(k)], fenced=True, flip_when="after-recheck")
        assert got["admitted"] == MALLORY_OPS + 2 and got["failed"] == k
    # One write is still enough to revert a bundle that holds that operation.
    one = run(own, [("M0", "open")], fenced=True, flip_when="after-recheck")
    assert one["failed"] == 1 and one["landed"] == 0

    # A check that reads the block number: passes in the trial, fails in a later block.
    check = lambda number: number == 12345
    assert check(12345) and not check(12346)

    assert 600_000 >= MAX_VERIFICATION_GAS > 200_000

    print("mallory.ops", MALLORY_OPS)
    print("shared.writes", 1)
    print("shared.broken", open_late["failed"])
    print("shared.write_gas", WRITE_GAS)
    print("own.writes_for_all", MALLORY_OPS)
    print("own.write_gas", MALLORY_OPS * WRITE_GAS)
    print("early.dropped", open_early["dropped"])
    print("fence.turned_away", MALLORY_OPS)
    print("cap.verification_gas", MAX_VERIFICATION_GAS)


if __name__ == "__main__":
    main()
