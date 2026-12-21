def end_of(meeting):
    return meeting[1]


def pick_meetings(meetings):
    meetings = sorted(meetings, key=end_of)
    picked, free_at = [], float("-inf")
    for start, end in meetings:
        if start >= free_at:
            picked.append((start, end))
            free_at = end
    return picked


def most_tasks(times, budget):
    count = used = 0
    for t in sorted(times):
        if used + t > budget:
            break
        used += t
        count += 1
    return count


def greedy_coins(coins, amount):
    taken = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            amount -= c
            taken.append(c)
    return taken
