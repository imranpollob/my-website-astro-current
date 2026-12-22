"""Largest Rectangle in Histogram (LeetCode 84). Every rung is its own function.

The code card shows largest_rectangle line for line.
"""


def largest_stretch(bars):
    """The obvious way: stretch every bar left and right until a shorter bar."""
    best = 0
    for i, h in enumerate(bars):
        left = right = i
        while left > 0 and bars[left - 1] >= h:
            left -= 1
        while right < len(bars) - 1 and bars[right + 1] >= h:
            right += 1
        best = max(best, h * (right - left + 1))
    return best


def largest_rectangle(bars):
    stack = []
    best = 0
    for right, h in enumerate(bars + [0]):
        while stack and bars[stack[-1]] >= h:
            tall = bars[stack.pop()]
            left = stack[-1] if stack else -1
            width = right - left - 1
            best = max(best, tall * width)
        stack.append(right)
    return best


# ---------- not shown as code: the independent brute force, the traces and the bug ----------
def largest_every_range(bars):
    """Every start and every end. Used only to check the rungs."""
    return max(min(bars[i:j]) * (j - i) for i in range(len(bars)) for j in range(i + 1, len(bars) + 1))


def stretch_all(bars):
    """For each bar: (first bar covered, last bar covered, area)."""
    out = []
    for i, h in enumerate(bars):
        left = right = i
        while left > 0 and bars[left - 1] >= h:
            left -= 1
        while right < len(bars) - 1 and bars[right + 1] >= h:
            right += 1
        out.append((left, right, h * (right - left + 1)))
    return out


def stretch_steps(bars):
    """How many other bars the obvious way walks over (the stopping bar is not counted)."""
    return sum(r - l for l, r, _ in stretch_all(bars))


def events(bars):
    """The steps the walk shows.

    ("arrive", i), ("pop", i, left wall, right wall, width, area, best so far), ("push", i, stack after)
    """
    stack, best, out = [], 0, []
    for right, h in enumerate(bars + [0]):
        out.append(("arrive", right))
        while stack and bars[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1
            width = right - left - 1
            best = max(best, bars[top] * width)
            out.append(("pop", top, left, right, width, bars[top] * width, best))
        stack.append(right)
        if right < len(bars):
            out.append(("push", right, tuple(stack)))
    return out


def largest_width_bug(bars):
    """The Watch out bug: the width starts at the popped bar, not after its left wall."""
    stack, best = [], 0
    for right, h in enumerate(bars + [0]):
        while stack and bars[stack[-1]] >= h:
            top = stack.pop()
            best = max(best, bars[top] * (right - top))
        stack.append(right)
    return best
