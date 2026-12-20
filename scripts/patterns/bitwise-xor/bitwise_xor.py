def single_number(nums):
    result = 0
    for num in nums:
        result ^= num
    return result


def missing_number(nums):
    n = len(nums) + 1
    result = 0
    for k in range(1, n + 1):
        result ^= k
    for num in nums:
        result ^= num
    return result


def xor_swap(x, y):
    x ^= y
    y ^= x
    x ^= y
    return x, y
