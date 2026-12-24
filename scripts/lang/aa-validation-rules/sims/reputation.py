"""ERC-7562's reputation formula, as written (constants at the time of writing)."""

MIN_INCLUSION_RATE_DENOMINATOR = 10
THROTTLING_SLACK = 10
BAN_SLACK = 50
BAN_OPS_SEEN_PENALTY = 10_000
THROTTLED_ENTITY_BUNDLE_COUNT = 4
THROTTLED_ENTITY_MEMPOOL_COUNT = 4
MIN_UNSTAKE_DELAY = 86_400


def status(seen, included):
    max_seen = seen // MIN_INCLUSION_RATE_DENOMINATOR
    if max_seen > included + BAN_SLACK:
        return "BANNED"
    if max_seen > included + THROTTLING_SLACK:
        return "THROTTLED"
    return "OK"


def first_seen(wanted, included=0):
    return next(n for n in range(1, 10_000) if status(n, included) == wanted)


def hourly(value):
    return value * 23 // 24


def main():
    # A paymaster whose operations keep failing the second check: seen grows, included does not.
    throttled, banned = first_seen("THROTTLED"), first_seen("BANNED")
    assert (throttled, banned) == (110, 510)
    assert status(throttled - 1, 0) == "OK" and status(banned - 1, 0) == "THROTTLED"
    # An honest one: most of what is seen lands.
    assert status(1_000, 900) == "OK"
    # Failing inside bundle creation: banned at once (GREP-040).
    assert status(BAN_OPS_SEEN_PENALTY, 0) == "BANNED"
    # The counts fade each hour, so a ban wears off.
    seen, hours = BAN_OPS_SEEN_PENALTY, 0
    while status(seen, 0) == "BANNED":
        seen, hours = hourly(seen), hours + 1
    assert 48 < hours < 96
    assert MIN_UNSTAKE_DELAY == 24 * 3600

    print("rep.throttled_at", throttled)
    print("rep.banned_at", banned)
    print("rep.bundle_count", THROTTLED_ENTITY_BUNDLE_COUNT)
    print("rep.ban_hours", hours)
    print("rep.unstake_days", MIN_UNSTAKE_DELAY // 86_400)


if __name__ == "__main__":
    main()
