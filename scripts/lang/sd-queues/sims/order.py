"""Two changes to one setting, two workers, the first one slow. Toy times."""
JOBS = [(1, 100, 3), (2, 50, 1)]            # (version, new daily limit, seconds its worker needs)


def run(check_version):
    limit, version, order = None, 0, []
    for v, value, _ in sorted(JOBS, key=lambda j: j[2]):      # both start at once; the quick one lands first
        order.append(value)
        if not check_version or v > version:
            limit, version = value, v
    return order, limit


print("sent: %d then %d" % (JOBS[0][1], JOBS[1][1]))
order, limit = run(False)
print(f"saved: {order[0]} then {order[1]}, limit ends at {limit}")
order2, limit2 = run(True)
print(f"with versions: the older change is skipped, limit ends at {limit2}")
assert order == [50, 100] and limit == 100 and limit2 == 50
