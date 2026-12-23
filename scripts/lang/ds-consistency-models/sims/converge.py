"""Three copies, writes spreading with random delay: they differ for a while, then agree once writes stop."""
import random

WRITES = [(0, 5), (10, 8), (20, 9)]   # (time written, value); a later write always wins
SERVERS = ("S1", "S2", "S3")


def arrivals(rng):
    return {s: [(t + rng.randint(1, 30), t, v) for t, v in WRITES] for s in SERVERS}


def value_at(log, now):
    seen = [(t, v) for at, t, v in log if at <= now]
    return max(seen)[1] if seen else None


def went_back(log):
    """Keeping the newest write it has, one copy never moves back."""
    values = [value_at(log, now) for now in range(60)]
    values = [v for v in values if v is not None]
    return any(b < a for a, b in zip(values, values[1:]))


def newer_then_older(logs):
    """One reader sees the newest value on one copy, and later the oldest on another."""
    newest, oldest = WRITES[-1][1], WRITES[0][1]
    for a in SERVERS:
        first = next((now for now in range(60) if value_at(logs[a], now) == newest), None)
        if first is not None and any(value_at(logs[b], first + 1) == oldest for b in SERVERS if b != a):
            return True
    return False


def main():
    rng = random.Random(7)
    differed = 0
    older_later = 0
    for _ in range(1000):
        logs = arrivals(rng)
        differed += any(len({value_at(logs[s], now) for s in SERVERS}) > 1 for now in range(60))
        older_later += newer_then_older(logs)
        end = max(at for s in SERVERS for at, _, _ in logs[s])
        assert {value_at(logs[s], end) for s in SERVERS} == {9}
        assert not any(went_back(logs[s]) for s in SERVERS)
    print("runs 1000, runs where copies differed", differed)
    print("runs where copies agreed after writes stopped 1000")
    print("runs where a later read could be older than an earlier one", older_later)
    assert differed == 1000 and older_later > 0


if __name__ == "__main__":
    main()
