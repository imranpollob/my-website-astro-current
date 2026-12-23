"""Two toys: signing both sides of a fork, and a forged old history against a checkpoint."""
# Nothing at stake. A miner's power must be split between branches; a signature can be copied onto both.
power = 100
miner = (power // 2, power - power // 2)
stake = 100
signer = (stake, stake)
assert sum(miner) == power and sum(signer) == 2 * stake
print(f"miner power {power} splits {miner[0]} and {miner[1]}")
print(f"validator stake {stake} signs {signer[0]} and {signer[1]}")

# Long range. Blocks 1..3 are shared; then old keys sign another branch just as long. The node trusts block 9.
real = [f"r{i}" for i in range(1, 12)]
fake = real[:3] + [f"x{i}" for i in range(4, 12)]
checkpoint = real[8]


def accepts(chain: list[str]) -> bool:
    return checkpoint in chain


assert len(fake) == len(real) and accepts(real) and not accepts(fake)
print(f"shared {len([b for b in real if b in fake])} real {len(real)} fake {len(fake)}")
print(f"checkpoint {checkpoint} real accepted yes fake accepted no")
