"""An app that opens a connection for every call. Does it close them?
One call arrives per tick. N1 keeps a slot until the connection is closed."""
from _fd import Table, TooManyOpenFiles, node

CALLS = 1000
IDLE = 5   # N1 closes a connection that has sat idle for this many calls


def run(limit=32, close=False, idle=None, calls=CALLS):
    t = node(limit)
    app = Table(limit)           # the app has its own table too
    for k in ("stdin", "stdout", "stderr"):
        app.open(k)
    held, served, first_fail, peak = [], 0, None, 0
    for tick in range(1, calls + 1):
        if idle:
            for item in [h for h in held if tick - h[1] >= idle]:
                t.close(item[0])
                held.remove(item)
        try:
            n = t.open("wallet")
        except TooManyOpenFiles:
            first_fail = first_fail or tick
            continue
        # With an idle timeout only N1's table is modelled: this run says nothing about the app's own.
        a = None if idle else app.open("socket")
        served += 1
        peak = max(peak, t.count("wallet"))
        if close:
            t.close(n)
            app.close(a)
        else:
            held.append((n, tick))
    return served, first_fail, peak, app.count()


served, first, peak, app_open = run()
assert (served, first) == (13, 14)
assert served + (CALLS - first + 1) == CALLS      # every call after the first failure fails too
assert app_open == 16 < 32                        # N1 runs out long before the app does
print(f"leak: {served} calls served, call {first} fails, then all fail; app holds {app_open}")

served_c, first_c, peak_c, _ = run(close=True)
assert (served_c, first_c, peak_c) == (CALLS, None, 1)
print(f"close: {served_c} calls served, at most {peak_c} slot in use")

lasts = {}
for limit in (32, 64, 1024):
    s, f, _, _ = run(limit=limit, calls=2000)
    assert f == s + 1 and s == limit - 19
    lasts[limit] = s
assert lasts == {32: 13, 64: 45, 1024: 1005}
print("leak lasts: " + ", ".join(f"limit {k} -> {v} calls" for k, v in lasts.items()))

served_i, first_i, peak_i, _ = run(idle=IDLE)
assert (served_i, first_i, peak_i) == (CALLS, None, IDLE)
print(f"idle close after {IDLE}: {served_i} calls served, at most {peak_i} wallet slots")
