"""Car Fleet (LeetCode 853). Every rung is its own function.

A car alone on the road needs (target - position) / speed hours. The code cards
show fleets_stack and car_fleet line for line.

Float division is safe here: with every input at most 1,000,000, two different
arrival times differ by at least one part in 10**12, far above float error.
"""


def fleets_brute(target, pos, speed):
    cars = list(zip(pos, speed))
    fleets = 0
    for p, s in cars:
        ahead = 0
        for q, v in cars:
            if q > p:
                ahead = max(ahead, (target-q)/v)
        if (target - p) / s > ahead:
            fleets += 1
    return fleets


def fleets_stack(target, pos, speed):
    stack = []
    cars = sorted(zip(pos, speed))
    for p, s in reversed(cars):
        hours = (target - p) / s
        if not stack or hours > stack[-1]:
            stack.append(hours)
    return len(stack)


def car_fleet(target, pos, speed):
    fleets, longest = 0, 0
    cars = sorted(zip(pos, speed))
    for p, s in reversed(cars):
        hours = (target - p) / s
        if hours > longest:
            fleets += 1
            longest = hours
    return fleets


def trace(target, pos, speed):
    """The steps the walks show: (position, speed, hours, action, stack after the step)."""
    stack, steps = [], []
    for p, s in sorted(zip(pos, speed), reverse=True):
        hours = (target - p) / s
        new = not stack or hours > stack[-1]
        if new:
            stack.append(hours)
        steps.append((p, s, hours, "new" if new else "join", tuple(stack)))
    return steps
