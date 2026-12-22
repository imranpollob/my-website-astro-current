def square_sum(n):
    total = 0
    while n > 0:
        n, digit = divmod(n, 10)
        total += digit * digit
    return total


def is_happy_seen(n):
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n)
        n = square_sum(n)
    return n == 1


def is_happy(n):
    slow = fast = n
    while True:
        slow = square_sum(slow)
        fast = square_sum(square_sum(fast))
        if slow == fast:
            return slow == 1


def chain(n):
    """The numbers from n up to the first repeat, and the value that repeats (1 repeats itself)."""
    seen = []
    while n not in seen:
        seen.append(n)
        n = square_sum(n)
    return seen, n


def trace(n):
    """Every step of the fast and slow walk, as (slow value, fast value)."""
    events = []
    slow = fast = n
    while True:
        slow = square_sum(slow)
        fast = square_sum(square_sum(fast))
        events.append((slow, fast))
        if slow == fast:
            return events
