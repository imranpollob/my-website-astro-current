"""Toy block packing shared by the sims. All values, sizes and pools are made up for the example.

A bundle has a value (what it pays the builder), a gas size and the set of pools it touches.
In the toy, two bundles that touch the same pool clash, so only one can go into a block.
"""
from collections import namedtuple
from itertools import combinations

Bundle = namedtuple("Bundle", "name value gas pools")


def bundle(name, value, gas, pools=()):
    return Bundle(name, value, gas, frozenset(pools))


def fits(picked, new, cap):
    if sum(b.gas for b in picked) + new.gas > cap:
        return False
    return all(not (b.pools & new.pools) for b in picked)


def value(block):
    return sum(b.value for b in block)


def greedy(bundles, cap, key):
    block = []
    for b in sorted(bundles, key=lambda b: (-key(b), b.name)):
        if fits(block, b, cap):
            block.append(b)
    return block


def by_value(b):
    return b.value


def per_gas(b):
    return b.value / b.gas


def per_room(b):
    return b.value / (b.gas * (1 + len(b.pools)))


RULES = (by_value, per_gas, per_room)


def portfolio(bundles, cap):
    """Run every rule and keep the most valuable block."""
    return max((greedy(bundles, cap, k) for k in RULES), key=value)


def exact(bundles, cap):
    """Best block by trying every set. Only for small inputs."""
    best = []
    for n in range(1, len(bundles) + 1):
        for chosen in combinations(bundles, n):
            if value(chosen) <= value(best):
                continue
            block = []
            for b in chosen:
                if not fits(block, b, cap):
                    break
                block.append(b)
            else:
                best = block
    return best
