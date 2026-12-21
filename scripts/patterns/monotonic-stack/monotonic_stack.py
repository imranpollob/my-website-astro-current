def next_greater(nums):
    answer = [-1] * len(nums)
    stack = []
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            answer[stack.pop()] = x
        stack.append(i)
    return answer


def daily_temperatures(temps):
    wait = [0] * len(temps)
    stack = []
    for day, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            prev = stack.pop()
            wait[prev] = day - prev
        stack.append(day)
    return wait


def largest_rectangle(bars):
    stack, best = [], 0
    for i, h in enumerate(bars + [0]):
        while stack and bars[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] + 1 if stack else 0
            area = bars[top] * (i - left)
            best = max(best, area)
        stack.append(i)
    return best
