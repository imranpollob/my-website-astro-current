"""A toy circuit breaker in front of a dead dependency (our numbers: trip after 5 failures).

A caller makes 10 calls a second. The dependency is down for the first 30 seconds.
A call to a dead dependency fails only after a 2 s timeout.
"""
RATE, DOWN_UNTIL, TIMEOUT, LIMIT, OPEN_FOR, END = 10, 300, 20, 5, 100, 400   # tenths of a second


def run(breaker):
    pending = []                       # (when the result is known, ok, is_trial)
    failures, state, opened = 0, "closed", 0
    hung, fast_fail, sent_to_dead, trials = 0, 0, 0, 0
    recovered_at = None
    log = []
    for t in range(END):               # one tenth of a second a step
        for item in [p for p in pending if p[0] == t]:
            pending.remove(item)
            _, ok, is_trial = item
            if state == "half-open" and is_trial:
                if ok:
                    state, failures, recovered_at = "closed", 0, t
                    log.append((t, "closed"))
                else:
                    state, opened = "open", t
                    log.append((t, "open"))
            elif state == "closed":
                failures = 0 if ok else failures + 1
                if breaker and failures >= LIMIT:
                    state, opened = "open", t
                    log.append((t, "open"))
        if state == "open" and t - opened >= OPEN_FOR:
            state = "half-open"
            log.append((t, "half-open"))
        is_trial = False
        if state == "open" or (state == "half-open" and any(p[2] for p in pending)):
            fast_fail += 1
            continue
        if state == "half-open":
            is_trial = True
            trials += 1
        ok = t >= DOWN_UNTIL
        if not ok:
            sent_to_dead += 1
        pending.append((t + (1 if ok else TIMEOUT), ok, is_trial))
    return sent_to_dead, fast_fail, trials, log, recovered_at


print(f"setup: {TIMEOUT // 10} s timeout, trips after {LIMIT} failures, stays open {OPEN_FOR // 10} s")
dead_no, fast_no, _, _, _ = run(False)
dead_yes, fast_yes, trials, log, closed_at = run(True)
print(f"no breaker: {dead_no} calls sent to the dead service, each waiting 2 s")
print(f"breaker: {dead_yes} calls sent to the dead service, {fast_yes} failed at once, {trials} trial calls")
for t, state in log:
    print(f"  {t / 10:.1f} s {state}")
print(f"breaker closed again at {closed_at / 10:.1f} s; the service was back at 30.0 s")
assert dead_no == 300 and fast_no == 0
assert dead_yes < dead_no / 8
assert closed_at >= DOWN_UNTIL
assert log[0][1] == "open" and [s for _, s in log[-2:]] == ["half-open", "closed"]
