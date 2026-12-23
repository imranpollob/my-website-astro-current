"""The walk: the price service hangs, four calls have timed out, then Alice opens the app."""
import _breaker

LIMIT_S = 1
WAIT_S = 10
b = _breaker.Breaker(wait=WAIT_S)
for t in range(-4, 0):                       # four earlier calls timed out
    assert b.call(t, works=False) == (True, False)
assert b.failures == 4 and b.state(0) == _breaker.CLOSED
print(f"earlier failures {b.failures}")

assert b.call(LIMIT_S, works=False) == (True, False)     # Alice's call gives up after the limit
assert b.failures == 5 and b.state(LIMIT_S) == _breaker.OPEN
print(f"alice waits {LIMIT_S} s, failures {b.failures}, breaker {b.state(LIMIT_S)}")
print("page: price saved and marked delayed, balance live")

assert b.call(LIMIT_S + 1, works=True) == (False, False)  # still open: not even sent
t = LIMIT_S + WAIT_S
assert b.state(t) == _breaker.HALF
assert b.call(t, works=True) == (True, True) and b.state(t) == _breaker.CLOSED
print(f"trial after {WAIT_S} s succeeds, breaker {b.state(t)}")
