"""One call a second to a service that is down for 30 seconds, with and without a breaker."""
import _breaker

DOWN_S = 30
b = _breaker.Breaker()
sent, seq = 0, []
for t in range(DOWN_S):
    was_sent, ok = b.call(t, works=False)
    sent += was_sent
    if was_sent:
        seq.append(t)
assert not ok and sent == 7
print(f"down {DOWN_S} s: without breaker {DOWN_S} calls, with breaker {sent}")
print("sent at " + " ".join(map(str, seq)))
# the service is back at second 30: the next trial closes the breaker
t = DOWN_S
while not b.call(t, works=True)[0]:
    t += 1
assert b.state(t) == _breaker.CLOSED
print(f"closed again at {t}")
