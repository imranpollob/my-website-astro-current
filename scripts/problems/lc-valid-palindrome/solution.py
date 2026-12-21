"""Valid Palindrome (LeetCode 125): every rung as its own function."""


def is_palindrome_copy(s):
    """The obvious way: build a cleaned copy, then compare it with its reverse."""
    clean = "".join(c.lower() for c in s if c.isalnum())
    return clean == clean[::-1]


def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        a, b = s[left], s[right]
        if not a.isalnum():
            left += 1
        elif not b.isalnum():
            right -= 1
        elif a.lower() != b.lower():
            return False
        else:
            left, right = left + 1, right - 1
    return True


def trace(s):
    """The events of is_palindrome, one per loop turn, for the walk cards."""
    left, right, events = 0, len(s) - 1, []
    while left < right:
        a, b = s[left], s[right]
        if not a.isalnum():
            events.append(("skip-left", left, right))
            left += 1
        elif not b.isalnum():
            events.append(("skip-right", left, right))
            right -= 1
        elif a.lower() != b.lower():
            events.append(("mismatch", left, right))
            return events, False
        else:
            events.append(("match", left, right))
            left, right = left + 1, right - 1
    events.append(("meet", left, right))
    return events, True
