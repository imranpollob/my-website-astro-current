"""Toy forced inclusion, plus the two waiting limits the cards name.

Constants, from fetched documents at the time of writing:
  OP Stack sequencing window: 3600 layer one blocks (specs.optimism.io/protocol/configurability.html)
  Arbitrum One force inclusion: delayBlocks 7200, a ceiling (docs.arbitrum.io ... deep-dives/sequencer)
  Ethereum slot: 12 seconds
The toy sequencer either takes transactions, censors Carol, or is offline.
"""
SLOT = 12
OP_WINDOW_BLOCKS = 3600
ARB_DELAY_BLOCKS = 7200

OP_HOURS = OP_WINDOW_BLOCKS * SLOT // 3600
ARB_HOURS = ARB_DELAY_BLOCKS * SLOT // 3600

TOY_WINDOW = 3  # toy rounds, not hours


def run(mode, direct, queued, rounds=6):
    """direct: senders handed to the sequencer in round 0. queued: senders who also wrote to the layer one queue."""
    landed = []
    for r in range(rounds):
        if r == 0 and mode != "offline":
            landed += [(w, r, "sequencer") for w in direct if not (mode == "censors" and w == "Carol")]
        if r == TOY_WINDOW:
            done = {w for w, _, _ in landed}
            landed += [(w, r, "forced") for w in queued if w not in done]
    return landed


if __name__ == "__main__":
    assert (OP_HOURS, ARB_HOURS) == (12, 24)
    print("op_window_blocks", OP_WINDOW_BLOCKS, "hours", OP_HOURS)
    print("arb_delay_blocks", ARB_DELAY_BLOCKS, "hours_at_most", ARB_HOURS)

    honest = run("ok", ["Alice", "Carol"], [])
    censor = run("censors", ["Alice", "Carol"], ["Carol"])
    offline = run("offline", ["Alice", "Bob"], ["Alice", "Carol"])
    assert [w for w, r, _ in honest if r == 0] == ["Alice", "Carol"]
    assert [w for w, r, _ in censor if r == 0] == ["Alice"] and censor[-1] == ("Carol", TOY_WINDOW, "forced")
    # offline: only the queued ones land, in the order they queued; Bob, who only asked the sequencer, does not
    assert [(w, how) for w, _, how in offline] == [("Alice", "forced"), ("Carol", "forced")]
    for name, res in (("honest", honest), ("censor", censor), ("offline", offline)):
        print(name, " ".join(f"{w}:{r}:{how}" for w, r, how in res))
