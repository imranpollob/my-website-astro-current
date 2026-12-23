"""Votes sent when every validator sends its vote straight to every other one, and the
messages of one leader round trip (votes in, one certificate out) for comparison."""


def all_to_all(n):
    return sum(1 for a in range(n) for b in range(n) if a != b)


def through_leader(n):
    return (n - 1) + (n - 1)


if __name__ == "__main__":
    for n in (4, 10, 100):
        print(f"{n} validators: one vote step {all_to_all(n)} | two vote steps {2 * all_to_all(n)} | "
              f"one leader round trip {through_leader(n)}")
    assert all_to_all(4) == 12 and all_to_all(10) == 90 and all_to_all(100) == 9900
    assert all_to_all(100) // all_to_all(10) == 110 and through_leader(100) == 198
