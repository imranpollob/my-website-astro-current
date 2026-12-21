"""Two Sum II: both solutions return one-based positions."""


def brute(numbers, target):
    for i in range(len(numbers)):
        for j in range(i + 1, len(numbers)):
            if numbers[i] + numbers[j] == target:
                return [i + 1, j + 1]
    return None


def two_sum(numbers, target):
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return [left + 1, right + 1]
        if total < target:
            left += 1
        else:
            right -= 1
    return None


def trace(numbers, target):
    left, right = 0, len(numbers) - 1
    result = []
    while left < right:
        total = numbers[left] + numbers[right]
        result.append((left, right, total))
        if total == target:
            break
        if total < target:
            left += 1
        else:
            right -= 1
    return result
