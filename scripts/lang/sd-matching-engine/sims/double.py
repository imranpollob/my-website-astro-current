"""The first design: several copies share one book in a database. A toy."""
import _facts as f

# Two copies, no lock. Each reads the same ask (order number 1), then writes what is left.
_, _, price, had, _ = f.RESTING_ORDERS[0]
ask = had
want = had
read_a, read_b = ask, ask
sold_a = min(want, read_a)
ask = read_a - sold_a
sold_b = min(want, read_b)
ask = read_b - sold_b
assert (had, price, sold_a + sold_b, ask) == (3, 102, 6, 0)
print(f"no lock: {sold_a + sold_b} sold from {had}")
print(f"each wants {want} from the ask at {price}, sees {read_b}, sells {sold_b}, left {ask}")

# With a lock on the market: one order at a time, each holding it for two database round trips.
hold_ns = f.ROUND_TRIPS * f.datacenter_round_trip_ns()
per_second = 10**9 // hold_ns
assert per_second == 1000                      # "one thousand a second"
waiting = f.PEAK_PER_MARKET - per_second
assert waiting == 9000


def done_in_one_second(copies):
    """Each copy takes the next order, waits for the one lock, and holds it while it works."""
    copy_free, lock_free, done = [0] * copies, 0, 0
    while done < f.PEAK_PER_MARKET:
        i = min(range(copies), key=copy_free.__getitem__)
        end = max(copy_free[i], lock_free) + hold_ns
        if end > 10**9:
            break
        copy_free[i] = lock_free = end
        done += 1
    return done


assert [done_in_one_second(c) for c in (1, 3, 30)] == [per_second] * 3   # "more copies do not help"
print(f"round trip ns {f.datacenter_round_trip_ns()}")
print(f"lock held per order ms {hold_ns // 10**6}")
print("orders done in one second with 1, 3 and 30 copies: " + " ".join(str(done_in_one_second(c)) for c in (1, 3, 30)))
print(f"with a lock: at most {per_second} a second")
print(f"peak {f.PEAK_PER_MARKET}, waiting after one second of peak {waiting}")
