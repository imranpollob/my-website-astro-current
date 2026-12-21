def ways(n):
    if n <= 1:
        return 1
    return ways(n - 1) + ways(n - 2)


def ways_memo(n, memo):
    if n <= 1:
        return 1
    if n not in memo:
        one = ways_memo(n - 1, memo)
        two = ways_memo(n - 2, memo)
        memo[n] = one + two
    return memo[n]


def ways_table(n):
    dp = [1] * (n + 1)
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]


def ways_two(n):
    prev, cur = 1, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur


def grid_paths(rows, cols):
    dp = [[1] * cols for _ in range(rows)]
    for r in range(1, rows):
        for c in range(1, cols):
            above = dp[r - 1][c]
            left = dp[r][c - 1]
            dp[r][c] = above + left
    return dp[rows - 1][cols - 1]
