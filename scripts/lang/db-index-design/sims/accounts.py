"""The general idea: an index on (owner, account) over six rows of an accounts table."""

UNSORTED = [("Bob", 7), ("Alice", 9), ("Bob", 2), ("Alice", 4), ("Bob", 11), ("Alice", 12)]
INDEX = sorted(UNSORTED)
WANTED = 7


def run_of(owner):
    return [i for i, (o, _) in enumerate(INDEX) if o == owner]


def check():
    at = run_of("Alice")
    assert at == list(range(at[0], at[0] + len(at)))                 # one run
    assert [INDEX[i][1] for i in at] == sorted(INDEX[i][1] for i in at)   # in number order
    # account numbers alone are not in order along the list, so no jump
    numbers = [a for _, a in INDEX]
    assert numbers != sorted(numbers)
    assert INDEX[run_of("Bob")[1]] == ("Bob", WANTED)


check()

if __name__ == "__main__":
    print(INDEX)
    print("Alice's run at", run_of("Alice"), "; account numbers along the list:", [a for _, a in INDEX])
