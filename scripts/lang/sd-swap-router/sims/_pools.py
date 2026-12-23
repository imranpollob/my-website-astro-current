"""A toy router over constant product pools. Every pool, token and cost here is made up.

The swap formula and its 0.3% fee are Uniswap v2's getAmountOut, with the same whole-number
rounding (UniswapV2Library.sol). Amounts are held in units of 10**-18 of a coin.
"""
from itertools import combinations

UNIT = 10 ** 18
GAS = UNIT // 2          # made up: each pool a swap touches costs half a silver of gas


def amount_out(amount_in, reserve_in, reserve_out):
    with_fee = amount_in * 997
    return with_fee * reserve_out // (reserve_in * 1000 + with_fee)


def pool(a, b):
    return (a * UNIT, b * UNIT)


# Three pools trade gold for silver at the same starting price, one for one.
DIRECT = {"big": pool(1000, 1000), "middle": pool(600, 600), "small": pool(400, 400)}
# A detour through copper: gold to copper, then copper to silver, at a slightly better rate.
DETOUR = [pool(700, 700), pool(700, 714)]


class Route:
    def __init__(self, name, pools):
        self.name, self.pools = name, pools

    def out(self, amount):
        for reserve_in, reserve_out in self.pools:
            amount = amount_out(amount, reserve_in, reserve_out) if amount else 0
        return amount


def routes(direct=None, detour=True):
    direct = direct or DIRECT
    found = [Route(n, [p]) for n, p in direct.items()]
    if detour:
        found.append(Route("copper", DETOUR))
    return found


def slices(chosen, amount, step=UNIT):
    """Hand out the trade one slice at a time, each to the route that pays most for it."""
    share = {r.name: 0 for r in chosen}
    got = {r.name: 0 for r in chosen}
    left = amount
    while left:
        piece = min(step, left)
        best = max(chosen, key=lambda r: r.out(share[r.name] + piece) - got[r.name])
        share[best.name] += piece
        got[best.name] = best.out(share[best.name])
        left -= piece
    return share, sum(got.values())


def net(chosen, gross):
    return gross - GAS * sum(len(r.pools) for r in chosen)


def best_route(amount, candidates=None, step=UNIT):
    """Try every set of routes, split across each, and keep the most silver after gas."""
    candidates = candidates or routes()
    best = None
    for n in range(1, len(candidates) + 1):
        for chosen in combinations(candidates, n):
            share, gross = slices(chosen, amount, step)
            if not all(share.values()):
                continue
            score = net(chosen, gross)
            if best is None or score > best[0]:
                best = (score, gross, share, chosen)
    return best


def coins(x, places=2):
    """Round down to a fixed number of decimals, for printing."""
    scale = 10 ** places
    v = x * scale // UNIT
    return f"{v // scale}.{v % scale:0{places}d}"


def near(x, places=2):
    return f"{x / UNIT:.{places}f}"
