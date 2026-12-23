"""Ten thousand withdrawals run as a saga with an outbox, under crashes, drops, resends and failures."""
from _toy import many

saga = many("saga")
assert saga["held"] == 0 and saga["paid twice or more"] == 0 and saga["paid and released"] == 0
assert saga["settled"] + saga["released"] == 10_000 and saga["released"] > 0 and saga["resent"] > 0
print("saga: settled {settled} released {released} left held {held}".format(**saga))
print(f"saga: paid twice or more {saga['paid twice or more']} paid and released {saga['paid and released']}")
print(f"saga: sent more than once {saga['resent']}")

timeout = many("timeout")
assert timeout["paid and released"] > 0
print(f"release on silence: paid and also released {timeout['paid and released']}")

fresh = many("fresh")
assert fresh["paid twice or more"] > 0
print(f"new nonce on each send: paid twice or more {fresh['paid twice or more']}")
