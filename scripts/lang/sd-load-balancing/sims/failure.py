"""A copy dies: how many requests hit it before the checks notice, what the rest must carry, what sticky sessions lose.

Toy model: four equal servers that can each do 100 requests a second. Checks every 2 seconds,
two failed checks in a row take a copy out. The copy dies 1 second after its last good check.
"""
RATE = 240                         # requests a second
CAP = 100
CHECK_EVERY, UNHEALTHY_AFTER = 2.0, 2
DIES = 1.0                         # seconds; the checks ran at 0 and pass, the next ones are at 2 and 4

# The first check after the death is at 2.0 s, the second at 4.0 s, and that second failure removes the copy.
checks = [CHECK_EVERY * k for k in range(0, 4)]
fails = [c for c in checks if c >= DIES]
removed_at = fails[UNHEALTHY_AFTER - 1]
assert fails[:2] == [2.0, 4.0] and removed_at == 4.0

lost = sum(1 for i in range(RATE * 6) if i % 4 == 3 and DIES <= i / RATE < removed_at)   # round robin, copy number 3 dies
print(f"requests sent to the dead copy: {lost}")
assert lost == 180 == 60 * (removed_at - DIES)

# Headroom: after the removal, the other three carry everything.
for rate in (240, 320):
    before, after = rate / 4 / CAP, rate / 3 / CAP
    print(f"{rate} a second: {before:.0%} busy with four, {after:.0%} with three")
assert 240 / 4 / CAP == 0.6 and round(240 / 3 / CAP, 2) == 0.8
assert 320 / 4 / CAP == 0.8 and 320 / 3 / CAP > 1.0

# Sticky sessions: 1000 users are tied to a server by their id. Cart lives in the server's memory, or in a shared store.
users = range(1000)
on_dead = [u for u in users if u % 4 == 2]
print(f"carts lost in memory: {len(on_dead)}; with a shared store: 0")
assert len(on_dead) == 250
# Shared store: every cart is found by user id, whichever copy answers.
store = {u: ["cart", u] for u in users}
assert all(store[u] == ["cart", u] for u in on_dead)
print("ok")
