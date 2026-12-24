"""Calls made by asking each address, against reading each block. The scale numbers are made up."""
SLOT_MS = 200          # target slot time, from Solana's finality page
PAGE = 1000            # most signatures one address-history call returns
USERS, ACCOUNTS_EACH, EVERY_S = 10_000, 2, 10
TOY_CALL_LIMIT = 1_600  # calls per second a made-up provider allows

addresses = USERS * ACCOUNTS_EACH
polls = addresses // EVERY_S
blocks_per_s = 1000 // SLOT_MS
print("addresses", addresses)
print("poll_calls_per_second", polls)
print("most_block_reads_per_second", blocks_per_s)
print("toy_call_limit", TOY_CALL_LIMIT, "polling_is_over_it", polls > TOY_CALL_LIMIT)
assert blocks_per_s < TOY_CALL_LIMIT < polls
assert (addresses, polls, blocks_per_s) == (20_000, 2_000, 5)
for users in (1_000, 5_000, 10_000, 20_000):
    print("users", users, "polls", users * ACCOUNTS_EACH // EVERY_S, "block_reads", blocks_per_s)


def history(signatures, last_seen):
    """Page newest-first, the way the address history call does, until the last one seen."""
    calls, before, got = 0, None, []
    while True:
        start = 0 if before is None else signatures.index(before) + 1
        page = signatures[start:start + PAGE]
        calls += 1
        for s in page:
            if s == last_seen:
                return calls, got
            got.append(s)
        if len(page) < PAGE:
            return calls, got
        before = page[-1]


newest_first = list(range(5000, 0, -1))
pages, new = history(newest_first, last_seen=2500)
print("new_signatures", len(new))
print("history_pages", pages)
print("detail_calls", len(new))
print("all_calls", pages + len(new))
assert (len(new), pages, pages + len(new)) == (2500, 3, 2503)
