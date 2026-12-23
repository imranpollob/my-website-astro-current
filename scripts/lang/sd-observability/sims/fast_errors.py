"""The database dies and most requests fail fast. The average latency falls. Toy model."""
from _stats import mean

OK_MS, FAIL_MS, FAILING = 40, 5, 80                 # made up: 80 of every 100 requests fail
NORMAL = [OK_MS] * 100
OUTAGE = [FAIL_MS] * FAILING + [OK_MS] * (100 - FAILING)
AVG_NORMAL, AVG_OUTAGE = mean(NORMAL), mean(OUTAGE)

assert AVG_NORMAL == 40 and AVG_OUTAGE == 12 and AVG_OUTAGE < AVG_NORMAL
assert mean([t for t in OUTAGE if t == OK_MS]) == OK_MS                    # successes alone did not speed up

if __name__ == "__main__":
    print(f"normal: average {AVG_NORMAL:g} ms, errors 0%")
    print(f"database down: average {AVG_OUTAGE:g} ms, errors {FAILING}%")
