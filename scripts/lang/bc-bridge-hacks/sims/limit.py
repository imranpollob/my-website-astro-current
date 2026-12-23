"""Toy rate limit, a bucket that refills: it caps a theft and buys time, it does not stop it."""

VAULT, CAPACITY, REFILL = 1000, 100, 10      # coins, bucket size, coins refilled per hour


def drain(limited, paused_after):
    """A thief takes all they can each hour until a monitor pauses the bridge after `paused_after` hours."""
    vault, bucket, taken, log = VAULT, CAPACITY, 0, []
    for hour in range(paused_after):
        if hour:
            bucket = min(CAPACITY, bucket + REFILL)
        want = vault if not limited else min(vault, bucket)
        vault -= want
        bucket -= want if limited else 0
        taken += want
        log.append(want)
    return taken, log


def allowed(amount, bucket=CAPACITY):
    return amount <= bucket


assert not allowed(VAULT) and allowed(CAPACITY)
free, _ = drain(False, 1)
quick, qlog = drain(True, 3)
slow, _ = drain(True, 24)
assert free == VAULT and qlog == [100, 10, 10] and quick == 120 and slow == 330
print("vault", VAULT, "bucket", CAPACITY, "refill per hour", REFILL)
print("one big withdrawal of", VAULT, "allowed", allowed(VAULT))
print("no limit taken", free)
print("limit and pause after 3 hours taken", quick, "steps", " ".join(map(str, qlog)))
print("limit and nobody looks for 24 hours taken", slow)
