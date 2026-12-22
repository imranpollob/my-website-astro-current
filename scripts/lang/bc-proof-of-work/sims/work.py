"""Toy chains: more blocks is not more work. Work per block is GetBitsProof from chain.cpp."""
from _pow import toy_target, work

honest = [toy_target(12)] * 4  # four blocks, about 4096 tries each
mallory = [toy_target(11)] * 6  # six easier blocks, about 2048 tries each
h, m = sum(map(work, honest)), sum(map(work, mallory))
assert len(mallory) > len(honest) and m < h
assert max((honest, mallory), key=lambda c: sum(map(work, c))) is honest
print(f"honest blocks {len(honest)} each {work(honest[0])} total {h}")
print(f"mallory blocks {len(mallory)} each {work(mallory[0])} total {m}")
