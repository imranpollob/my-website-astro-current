"""A toy transfers table, stored by rows and by columns.

Toy models. The 8 kB page and its 24 byte header and 4 byte line pointer are the
PostgreSQL figures ("Database Page Layout"), and the 200 byte row is Part 1's
made-up one. An address is 20 bytes, a transaction hash 32 bytes and an ERC-20
amount (uint256) 32 bytes. The 8 byte block number, the three coins, the amounts
and the encodings below are made up for the example.
"""
import math
import random

PAGE, HEADER, SLOT = 8192, 24, 4
ROW = 200                                   # bytes a row takes in the row store
ROWS = 1_000_000
BLOCKS_PER_DAY = 7200                       # toy: one block every 12 seconds
DAYS = 365
SEED = 7
COINS = (("coin A", 600_000), ("coin B", 300_000), ("coin C", 100_000))
WIDTHS = {"block": 8, "hash": 32, "from": 20, "to": 20, "token": 20, "amount": 32}
NEEDED = ("block", "token", "amount")
CODE, COUNT = 1, 4                          # bytes: a dictionary code, a run length


def rows_per_page():
    return (PAGE - HEADER) // (ROW + SLOT)


def table(rows=ROWS, seed=SEED):
    """Three columns in arrival (block) order: block, coin code, amount in micro units."""
    rng = random.Random(seed)
    block = sorted(rng.randrange(DAYS * BLOCKS_PER_DAY) for _ in range(rows))
    coin = [c for c, (_, n) in enumerate(COINS) for _ in range(n * rows // ROWS)]
    rng.shuffle(coin)
    amount = [int(10 ** rng.uniform(6, 12)) for _ in range(rows)]
    return block, coin, amount


def daily_volume(block, coin, amount, sign=None):
    out = {}
    for i, b in enumerate(block):
        key = (b // BLOCKS_PER_DAY, coin[i])
        out[key] = out.get(key, 0) + amount[i] * (1 if sign is None else sign[i])
    return out


def row_scan_bytes(rows=ROWS):
    """Every page of the heap: the sum needs every row of the year."""
    pages = math.ceil(rows / rows_per_page())
    return pages, pages * PAGE


def column_bytes(names, rows=ROWS):
    return sum(WIDTHS[n] for n in names) * rows


# ---------- encodings ----------
def varint(n):
    out = bytearray()
    while True:
        b, n = n & 0x7F, n >> 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def unvarints(data):
    n = shift = 0
    for b in data:
        n |= (b & 0x7F) << shift
        if b & 0x80:
            shift += 7
        else:
            yield n
            n = shift = 0


def zigzag(n):
    return n * 2 if n >= 0 else -n * 2 - 1


def unzigzag(z):
    return z // 2 if z % 2 == 0 else -(z + 1) // 2


def delta_encode(values):
    out, prev = bytearray(), 0
    for v in values:
        out += varint(zigzag(v - prev))
        prev = v
    return bytes(out)


def delta_decode(data):
    out, prev = [], 0
    for z in unvarints(data):
        prev += unzigzag(z)
        out.append(prev)
    return out


def trim_encode(values):
    """Each number with only the bytes it needs."""
    return b"".join(varint(v) for v in values)


def runs(codes):
    out = []
    for c in codes:
        if out and out[-1][0] == c:
            out[-1][1] += 1
        else:
            out.append([c, 1])
    return out


def rle_bytes(codes):
    return len(runs(codes)) * (CODE + COUNT)


def dictionary_bytes():
    return len(COINS) * WIDTHS["token"]


def sort_by_coin_then_block(block, coin, amount):
    """One order for every column: position i still means the same transfer."""
    order = sorted(range(len(coin)), key=lambda i: (coin[i], block[i]))
    return [block[i] for i in order], [coin[i] for i in order], [amount[i] for i in order]
