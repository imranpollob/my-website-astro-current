"""A toy: a node that was offline must replay blocks faster than the chain makes new ones.

speed = days of chain history this computer can replay in one day, at today's block size. A block `times`
bigger holds `times` more work, so the speed drops by the same factor. Real time to catch up on `behind`
days is behind / (speed - 1) days, because the chain keeps growing; at speed 1 or less it never does.
"""
SPEED, BEHIND = 5.0, 20.0                 # toy values: five times faster than the chain, twenty days behind


def gap(day, times):
    """Days of history still to replay after `day` days."""
    return max(0.0, BEHIND + day - day * SPEED / times)


def caught_up(times):
    s = SPEED / times
    return BEHIND / (s - 1) if s > 1 else None


assert caught_up(1) == 5.0 and caught_up(10) is None
assert gap(5, 1) == 0 and gap(5, 10) == 22.5
print(f"speed {SPEED:g} behind {BEHIND:g}")
for times in (1, 10):
    print(f"times {times} speed {SPEED / times:g} gaps " + " ".join(f"{gap(d, times):g}" for d in range(6)))
print(f"small caught up in days {caught_up(1):g}")
print("big caught up never")
