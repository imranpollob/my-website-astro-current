"""Blob size and lifetime from the specs, and a toy price that follows EIP-4844's shape.

Constants: presets/mainnet/deneb.yaml and configs/mainnet.yaml of ethereum/consensus-specs.
The price here is a toy: real target, maximum and update fraction change between upgrades.
"""
import math
from datetime import datetime, timezone

FIELD_ELEMENTS_PER_BLOB, BYTES_PER_FIELD_ELEMENT = 4096, 32
MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS = 4096
SLOTS_PER_EPOCH, SECONDS_PER_SLOT = 32, 12


def main():
    size = FIELD_ELEMENTS_PER_BLOB * BYTES_PER_FIELD_ELEMENT
    assert size == 131072 and size // 1024 == 128
    print(f"blob bytes {size} kib {size // 1024}")

    seconds = MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS * SLOTS_PER_EPOCH * SECONDS_PER_SLOT
    assert seconds * 1000 == 1572864000  # MIN_BLOB_DATA_RETENTION_MS in the config
    days = seconds / 86400
    assert round(days) == 18
    window = 7  # days, part 23's "about a week"
    assert window < days
    print(f"kept epochs {MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS} days {days:.1f} window_days {window} spare_days {days - window:.1f}")

    # PeerDAS arrived with Fulu: FULU_FORK_EPOCH in the config, counted from the beacon chain's genesis time
    genesis, fulu_epoch = 1606824023, 411392
    live = datetime.fromtimestamp(genesis + fulu_epoch * SLOTS_PER_EPOCH * SECONDS_PER_SLOT, timezone.utc)
    assert (live.year, live.month, live.day) == (2025, 12, 3)
    print(f"peerdas live December {live.year}")

    # toy blob price: excess over the target piles up, the price grows with the exponential of it
    target, floor, fraction, excess = 3, 1.0, 6.0, 0
    used = [3, 6, 6, 6, 5, 2, 0, 0, 1]
    prices = []
    for u in used:
        excess = max(0, excess + u - target)
        prices.append(floor * math.exp(excess / fraction))
    for i in range(1, len(used)):
        if used[i] > target:
            assert prices[i] > prices[i - 1]
        elif used[i] < target:
            assert prices[i] < prices[i - 1] or prices[i] == floor
        else:
            assert prices[i] == prices[i - 1]
    assert min(prices) >= floor
    print(f"toy target {target} used {' '.join(map(str, used))}")
    print("toy price " + " ".join(f"{p:.2f}" for p in prices))


if __name__ == "__main__":
    main()
