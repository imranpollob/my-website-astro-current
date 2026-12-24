"""Toy model (labelled): two banks and a custodian with their own books, then one shared record.

Money in millions."""

trades = [(1, "bonds", 100), (2, "bonds", 250), (3, "bonds", 80)]

# Separate books: each firm types its own copy. Bank B typed trade 2 wrong.
book_a = {n: amt for n, _, amt in trades}
book_b = {n: amt for n, _, amt in trades}
book_b[2] = 205
book_c = {n: amt for n, _, amt in trades}     # the custodian's copy

breaks = [(n, book_a[n], book_b[n]) for n in sorted(book_a) if book_a[n] != book_b[n]]
assert breaks == [(2, 250, 205)]
assert [n for n in sorted(book_a) if book_a[n] != book_c[n]] == []

# Shared record: one entry per trade, written only if both banks sign the same terms.
shared = {}


def write(n, signed_by_a, signed_by_b):
    if signed_by_a != signed_by_b:
        return False                        # the typo is caught before anything is recorded
    shared[n] = signed_by_a
    return True


rejected = [n for n in sorted(book_a) if not write(n, book_a[n], book_b[n])]
assert rejected == [2] and 2 not in shared
assert write(2, 250, 250)                   # fixed, then signed again
assert shared == book_a                     # one record; there is no second copy to differ

print("trades", " ".join(f"{n}:{amt}" for n, _, amt in trades))
print(f"separate books break trade {breaks[0][0]} bank_a {breaks[0][1]} bank_b {breaks[0][2]}")
print("custodian book " + " ".join(f"{n}:{book_c[n]}" for n in sorted(book_c)))
print("shared record rejects mismatched trade", " ".join(str(n) for n in rejected))
