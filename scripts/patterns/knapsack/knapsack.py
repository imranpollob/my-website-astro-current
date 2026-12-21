def knapsack(items, cap):
    best = [[0] * (cap + 1)]
    for w, v in items:
        above = best[-1]
        row = above[:]
        for c in range(w, cap + 1):
            skip = above[c]
            take = above[c - w] + v
            row[c] = max(skip, take)
        best.append(row)
    return best[-1][cap]


def knapsack_row(items, cap):
    best = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1):
            take = best[c - w] + v
            best[c] = max(best[c], take)
    return best[cap]


def can_split(nums):
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    can = [True] + [False] * half
    for x in nums:
        for s in range(half, x - 1, -1):
            if can[s - x]:
                can[s] = True
    return can[half]
