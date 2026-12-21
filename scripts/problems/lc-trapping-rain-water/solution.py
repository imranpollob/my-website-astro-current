"""Three ways to count trapped water."""


def trap_brute(height):
    total = 0
    for i in range(len(height)):
        total += min(max(height[:i + 1]), max(height[i:])) - height[i]
    return total


def trap_arrays(height):
    if not height:
        return 0
    left = [0] * len(height)
    right = [0] * len(height)
    for i in range(len(height)):
        left[i] = max(left[i - 1] if i else 0, height[i])
    for i in range(len(height) - 1, -1, -1):
        right[i] = max(right[i + 1] if i + 1 < len(height) else 0, height[i])
    return sum(min(left[i], right[i]) - height[i] for i in range(len(height)))


def trap(height):
    left, right = 0, len(height) - 1
    lmax = rmax = total = 0
    while left <= right:
        if lmax <= rmax:
            lmax = max(lmax, height[left])
            total += lmax - height[left]
            left += 1
        else:
            rmax = max(rmax, height[right])
            total += rmax - height[right]
            right -= 1
    return total
