def subsets(nums):
    result = [[]]
    for num in nums:
        n = len(result)
        for i in range(n):
            result.append(result[i] + [num])
    return result


def subsets_with_dups(nums):
    nums = sorted(nums)
    result = [[]]
    new_start = 0
    for k, num in enumerate(nums):
        start = 0
        if k > 0 and num == nums[k - 1]:
            start = new_start
        new_start = len(result)
        for i in range(start, new_start):
            result.append(result[i] + [num])
    return result
