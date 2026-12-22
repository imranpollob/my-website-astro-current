"""Single Number (LeetCode 136): every rung as its own function."""


def single_number_scan(nums):
    """The obvious way: for each number, search the list for its partner."""
    for i, x in enumerate(nums):
        has_partner = False
        for j, y in enumerate(nums):
            if i != j and x == y:
                has_partner = True
                break
        if not has_partner:
            return x


def single_number_set(nums):
    """Keep the numbers that are still waiting for a partner."""
    waiting = set()
    for x in nums:
        if x in waiting:
            waiting.remove(x)
        else:
            waiting.add(x)
    return waiting.pop()


def single_number(nums):
    result = 0
    for x in nums:
        result ^= x
    return result


def trace_scan(nums):
    """One event per searched number: (i, x, positions looked at, partner position or None)."""
    events = []
    for i, x in enumerate(nums):
        looked, partner = [], None
        for j, y in enumerate(nums):
            if i != j:
                looked.append(j)
                if x == y:
                    partner = j
                    break
        events.append((i, x, looked, partner))
        if partner is None:
            return events, x
    return events, None


def trace_set(nums):
    """One event per number: (x, "add" or "remove", numbers waiting afterwards, oldest first)."""
    waiting, events = [], []
    for x in nums:
        if x in waiting:
            waiting.remove(x)
            events.append((x, "remove", list(waiting)))
        else:
            waiting.append(x)
            events.append((x, "add", list(waiting)))
    return events, waiting[0]


def trace_xor(nums):
    """One event per number: (x, result before, result after)."""
    result, events = 0, []
    for x in nums:
        before = result
        result ^= x
        events.append((x, before, result))
    return events, result
