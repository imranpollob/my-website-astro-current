def build_prefix(nums):
    prefix = [0]
    for x in nums:
        prefix.append(prefix[-1] + x)
    return prefix


def range_sum(prefix, left, right):
    return prefix[right + 1] - prefix[left]


def count_subarrays(nums, target):
    seen = {0: 1}
    total = count = 0
    for x in nums:
        total += x
        count += seen.get(total - target, 0)
        seen[total] = seen.get(total, 0) + 1
    return count


def build_prefix_2d(grid):
    rows, cols = len(grid), len(grid[0])
    pre = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            pre[r + 1][c + 1] = (grid[r][c] + pre[r][c + 1]
                                 + pre[r + 1][c] - pre[r][c])
    return pre


def rect_sum(pre, r1, c1, r2, c2):
    return (pre[r2 + 1][c2 + 1] - pre[r1][c2 + 1]
            - pre[r2 + 1][c1] + pre[r1][c1])
