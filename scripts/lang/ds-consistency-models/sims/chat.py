"""The lunch chat: causal order holds, but readers see the two replies in different orders."""
from itertools import permutations

QUESTION, YES, NO = "lunch?", "yes", "no"
CAUSES = {QUESTION: [], YES: [QUESTION], NO: [QUESTION]}   # each reply was written after reading the question

# what each reader sees, in the order it arrives
VIEWS = {"Carol": [QUESTION, YES, NO], "Dan": [QUESTION, NO, YES]}
BROKEN = [YES, QUESTION, NO]


def causal(view):
    """No message shows up before a message that caused it."""
    return all(cause in view[:i] for i, m in enumerate(view) for cause in CAUSES[m])


def one_shared_order(views):
    """Is there one order of all messages that every reader's view is a prefix of?"""
    return any(all(list(order[:len(v)]) == v for v in views) for order in permutations(CAUSES))


def main():
    for name, view in VIEWS.items():
        print(name, "sees", ", ".join(view), "| causal", "yes" if causal(view) else "no")
        assert causal(view)
    assert not one_shared_order(list(VIEWS.values()))
    print("one shared order for both readers: no")
    assert not causal(BROKEN)
    print("answer before question: causal no")


if __name__ == "__main__":
    main()
