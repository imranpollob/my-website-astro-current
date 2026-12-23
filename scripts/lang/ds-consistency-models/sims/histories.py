"""Alice's points, checked by brute force: which promise does each history keep?"""
from _history import linearizable, monotonic_reads, read_your_writes, sequential

OLD, NEW = 5, 8

# (client, kind, value, start, end)
ONE_COPY = [("Alice", "w", NEW, 1, 4), ("Bob", "r", OLD, 2, 3), ("Bob", "r", NEW, 5, 6)]
LATE_READ = [("Alice", "w", NEW, 1, 2), ("Bob", "r", OLD, 3, 4), ("Bob", "r", NEW, 5, 6)]
GOES_BACK = [("Alice", "w", NEW, 1, 2), ("Bob", "r", NEW, 3, 4), ("Bob", "r", OLD, 5, 6)]
FORGETS = [("Alice", "w", NEW, 1, 2), ("Alice", "r", OLD, 3, 4)]

HISTORIES = {"one_copy": ONE_COPY, "late_read": LATE_READ, "goes_back": GOES_BACK, "forgets": FORGETS}


def verdict(ops):
    return (linearizable(ops, OLD) is not None, sequential(ops, OLD) is not None,
            monotonic_reads(ops), read_your_writes(ops))


def main():
    print("history  linearizable sequential monotonic_reads read_your_writes")
    for name, ops in HISTORIES.items():
        print(name, *("yes" if x else "no" for x in verdict(ops)))
    assert verdict(ONE_COPY) == (True, True, True, True)
    assert verdict(LATE_READ) == (False, True, True, True)
    assert verdict(GOES_BACK) == (False, False, False, True)
    assert verdict(FORGETS) == (False, False, True, False)
    order = sequential(LATE_READ, OLD)
    text = " ".join(f"{c}:{k}{v}" for c, k, v, _, _ in order)
    print("one order for late_read:", text)
    assert [(c, k, v) for c, k, v, _, _ in order] == [("Bob", "r", OLD), ("Alice", "w", NEW), ("Bob", "r", NEW)]


if __name__ == "__main__":
    main()
