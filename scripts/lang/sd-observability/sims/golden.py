"""A service that can finish 100 requests a second while traffic climbs. Toy model in one-second steps."""
CAPACITY, ROOM, SERVICE_MS = 100, 100, 10          # requests a second, waiting places, work time
TRAFFIC = [60] * 5 + [80] * 5 + [95] * 5 + [110] * 10 + [130] * 5


def run():
    waiting, rows = 0, []
    for second, arrivals in enumerate(TRAFFIC, 1):
        have = waiting + arrivals
        done = min(CAPACITY, have)
        left = have - done
        refused = max(0, left - ROOM)
        waiting = left - refused
        latency = SERVICE_MS + 1000 * waiting // CAPACITY
        rows.append((second, arrivals, 100 * done // CAPACITY, latency, round(100 * refused / arrivals)))
    return rows


ROWS = run()
FULL = next(s for s, _, sat, _, _ in ROWS if sat == 100)
SLOWER = next(s for s, _, _, lat, _ in ROWS if lat > SERVICE_MS)
FAILING = next(s for s, _, _, _, err in ROWS if err > 0)

assert FULL == SLOWER < FAILING                    # full, then slow, then refusing
assert ROWS[0][3] == SERVICE_MS and max(r[3] for r in ROWS) == 1010
assert max(r[4] for r in ROWS) == 23

if __name__ == "__main__":
    for second, arrivals, sat, latency, errors in ROWS:
        print(f"t={second}: traffic {arrivals}/s, saturation {sat}%, latency {latency} ms, errors {errors}%")
    print(f"full at t={FULL}, errors from t={FAILING}")
