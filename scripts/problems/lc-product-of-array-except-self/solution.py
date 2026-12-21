"""Product of Array Except Self (LeetCode 238). Every rung is its own function.

The code cards show product_fast line for line (and product_brute on the cost card).
"""


def product_brute(nums):
    answer = []
    for i in range(len(nums)):
        product = 1
        for j in range(len(nums)):
            if j != i:
                product *= nums[j]
        answer.append(product)
    return answer


def product_arrays(nums):
    n = len(nums)
    before = [1] * n
    after = [1] * n
    for i in range(1, n):
        before[i] = before[i - 1] * nums[i - 1]
    for i in range(n - 2, -1, -1):
        after[i] = after[i + 1] * nums[i + 1]
    answer = []
    for i in range(n):
        answer.append(before[i] * after[i])
    return answer


def product_fast(nums):
    n = len(nums)
    ans = [1] * n
    for i in range(1, n):
        ans[i] = ans[i - 1] * nums[i - 1]
    after = 1
    for i in range(n - 1, -1, -1):
        ans[i] *= after
        after *= nums[i]
    return ans


def before_after(nums):
    """The two arrays the walk shows: product of everything before i, and of everything after i."""
    n = len(nums)
    before, after = [1] * n, [1] * n
    for i in range(1, n):
        before[i] = before[i - 1] * nums[i - 1]
    for i in range(n - 2, -1, -1):
        after[i] = after[i + 1] * nums[i + 1]
    return before, after


def trace_fast(nums):
    """The right-to-left pass of product_fast: (i, answer[i] before, after variable, answer[i] after, new after)."""
    n = len(nums)
    answer = [1] * n
    for i in range(1, n):
        answer[i] = answer[i - 1] * nums[i - 1]
    after, steps = 1, []
    for i in range(n - 1, -1, -1):
        was = answer[i]
        answer[i] *= after
        steps.append((i, was, after, answer[i], after * nums[i]))
        after *= nums[i]
    return answer, steps
