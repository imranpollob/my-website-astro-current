"""Toy rolling deploy and blue-green switch: ten copies, two at a time, a health check before traffic."""
COPIES, BATCH = 10, 2


def rolling(healthy, correct=True):
    """healthy: does a new copy pass its health check? correct: does it give right answers?"""
    fleet = ["old"] * COPIES
    steps, low, mixed = 0, COPIES, 0
    for start in range(0, COPIES, BATCH):
        batch = range(start, start + BATCH)
        for i in batch:
            fleet[i] = "starting"          # out of the load balancer
        serving = sum(v in ("old", "new") for v in fleet)
        low = min(low, serving)
        if not healthy:
            return fleet, steps, low, mixed, serving
        for i in batch:
            fleet[i] = "new"               # passed the check, gets traffic
        steps += 1
        mixed += len(set(fleet)) > 1
    return fleet, steps, low, mixed, COPIES


fleet, steps, low, mixed, serving = rolling(healthy=True)
assert steps == 5 and low == 8 and mixed == 4 and fleet == ["new"] * 10
print(f"rolling copies {COPIES} batch {BATCH} steps {steps} serving {low}")

fleet, steps, low, mixed, serving = rolling(healthy=False)
assert steps == 0 and serving == 8 and fleet.count("old") == 8
print(f"unhealthy stops after batch 1, old still serving {serving}")

# A bug that answers the health check but gets payments wrong reaches every copy.
fleet, steps, low, mixed, serving = rolling(healthy=True, correct=False)
assert fleet == ["new"] * 10
print(f"passes check but wrong: bad copies at the end {fleet.count('new')}")

# Blue-green: a full second set runs beside the first, and the router switches all at once.
blue, green = ["old"] * COPIES, ["new"] * COPIES
router = blue
share = lambda: sum(v == "new" for v in router) / len(router)
assert share() == 0
router = green
assert share() == 1
router = blue
assert share() == 0
print(f"bluegreen servers {len(blue) + len(green)} share after flip 100 after flip back 0")
