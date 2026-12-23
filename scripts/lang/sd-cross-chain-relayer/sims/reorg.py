"""A toy home chain with random reorgs, and a relayer that delivers after k blocks or after finality."""
import random

from _facts import TOY_MESSAGES, TOY_UNFINAL, TOY_WAITS


def run(wait, seed=7):
    """wait: confirmations needed (the block itself counts as one), or "final".
    Returns (messages sent, deliveries, deliveries with nothing behind them)."""
    rng = random.Random(seed)
    chain, delivered, sent = [[]], {}, 0       # chain: one list of message keys per block
    deepest = 0

    def relay():
        need = TOY_UNFINAL + 1 if wait == "final" else wait
        top = len(chain) - need
        for height in range(max(0, top - 2 * TOY_UNFINAL), top + 1):
            for key in chain[height]:
                delivered.setdefault(key, height)

    while sent < TOY_MESSAGES or len(chain) < 2:
        if rng.random() < 0.02 and len(chain) > TOY_UNFINAL:            # a reorg
            depth = rng.choices([1, 2, 3, 4], weights=[75, 17, 6, 2])[0]
            assert depth < TOY_UNFINAL
            deepest = max(deepest, depth)
            gone = [key for block in chain[-depth:] for key in block]
            del chain[-depth:]
            # most transactions come back on the new branch, some never do
            back = [key for key in gone if rng.random() < 0.9]
            chain.append(back)
        block = []
        for _ in range(rng.randint(0, 2)):
            if sent < TOY_MESSAGES:
                sent += 1
                block.append(sent)
        chain.append(block)
        relay()
    for _ in range(TOY_UNFINAL + 1):           # quiet blocks until everything is final
        chain.append([])
        relay()
    on_chain = {key for block in chain for key in block}
    unbacked = sum(1 for key in delivered if key not in on_chain)
    assert on_chain <= set(delivered)          # every message that survived did arrive
    return sent, len(delivered), unbacked, deepest


one, few = TOY_WAITS
results = {w: run(w) for w in (one, few, "final")}
assert results[one][2] > results[few][2] > results["final"][2] == 0
assert 1 < results[one][3] < TOY_UNFINAL        # reorgs deeper than one block did happen
for w, (sent, got, bad, _) in results.items():
    print(f"wait {w}: sent {sent} delivered {got} unbacked {bad}")
