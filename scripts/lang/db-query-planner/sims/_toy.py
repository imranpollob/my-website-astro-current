"""A toy indexer: a transfers table, a prices table, three join plans and a toy planner.

Work is counted while the joins run. The weights are PostgreSQL's default planner
cost settings (seq_page_cost, random_page_cost, cpu_tuple_cost). Everything else is
a toy rule: one index lookup reads one page by jumping, and nothing is cached.
"""
import random

SEQ_PAGE, JUMP_PAGE, CPU_ROW = 1.0, 4.0, 0.01
PAGE_ROWS = 100
TOKENS, DAYS = 100, 365
OLD_ROWS, ROWS, ALICE_ROWS = 200, 200_000, 20

SCAN, HASH, LOOP = "scan all, hash", "index, hash", "index, loop"
PLANS = (SCAN, HASH, LOOP)


def prices():
    rng = random.Random(7)
    return {(t, d): rng.randrange(1, 1000) for t in range(TOKENS) for d in range(DAYS)}


def transfers():
    """The first OLD_ROWS rows were there before the backfill, and hold all of Alice's."""
    rng = random.Random(11)
    alice = set(rng.sample(range(OLD_ROWS), ALICE_ROWS))
    rows = []
    for i in range(ROWS):
        who = "Alice" if i in alice else "u%d" % rng.randrange(5000)
        rows.append((who, rng.randrange(TOKENS), rng.randrange(DAYS)))
    return rows


def pages(n):
    return (n + PAGE_ROWS - 1) // PAGE_ROWS


def run(plan, rows, price, match):
    """Run one plan over the rows where match(row) is true. Returns (joined rows, work).

    match() stands for a condition that an index covers, so an index plan touches
    only the matching rows.
    """
    seq = jump = cpu = 0
    index = [i for i, r in enumerate(rows) if match(r)]  # stands in for the index
    if plan == SCAN:
        seq += pages(len(rows))
        found = []
        for i, r in enumerate(rows):
            cpu += 1
            if match(r):
                found.append(i)
    else:
        found = []
        for i in index:
            jump += 1
            cpu += 1
            found.append(i)
    out = []
    if plan == LOOP:
        for i in found:
            _, token, day = rows[i]
            jump += 1
            cpu += 1
            out.append((i, price[token, day]))
    else:
        table = {}
        seq += pages(len(price))
        for key, value in price.items():
            table[key] = value
            cpu += 1
        for i in found:
            _, token, day = rows[i]
            cpu += 1
            out.append((i, table[token, day]))
    return out, round(seq * SEQ_PAGE + jump * JUMP_PAGE + cpu * CPU_ROW, 2)


def cost(plan, matched, table_rows=ROWS, price_rows=TOKENS * DAYS):
    """The planner's price for a plan, given how many rows it believes will match."""
    hashing = pages(price_rows) * SEQ_PAGE + price_rows * CPU_ROW + matched * CPU_ROW
    by_index = matched * (JUMP_PAGE + CPU_ROW)
    if plan == SCAN:
        c = pages(table_rows) * SEQ_PAGE + table_rows * CPU_ROW + hashing
    elif plan == HASH:
        c = by_index + hashing
    else:
        c = by_index + matched * (JUMP_PAGE + CPU_ROW)
    return round(c, 2)


def choose(matched):
    return min(PLANS, key=lambda p: cost(p, matched))


def analyze(rows, value):
    """Toy ANALYZE: remember the share of the table that one receiver owns."""
    return sum(1 for r in rows if r[0] == value) / len(rows)


def estimate(share, current_rows):
    """Like PostgreSQL, scale by the table's current size, but keep the old share."""
    return round(share * current_rows)
