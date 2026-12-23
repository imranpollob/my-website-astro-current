"""How the number of halvings grows with the length of the trace."""


def rounds(n):
    count = 0
    while n > 1:
        n = (n + 1) // 2  # the worst case keeps the larger half
        count += 1
    return count


# 2**23 is the instruction range of the one-step level in Arbitrum's BoLD introduction
for n, want in ((1024, 10), (2048, 11), (2 ** 20, 20), (2 ** 23, 23)):
    assert rounds(n) == want
    print(f"steps {n} rounds {want}")
assert rounds(2 * 1024) == rounds(1024) + 1
assert 8_000_000 < 2 ** 23 < 9_000_000
