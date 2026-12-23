"""A toy payment API: lost replies, retries, idempotency keys and two copies arriving at once.

Behaviour follows Stripe's docs (idempotent requests; low-level error handling): the reply is saved
under the key, a retry gets the saved reply, the same key with different parameters is an error,
and a request whose key is still being worked on gets a conflict (409).
"""


class Api:
    def __init__(self):
        self.alice, self.bob, self.saved = 20, 0, {}

    def pay(self, amount):
        if amount > self.alice:
            return "not_enough_coins"
        self.alice -= amount
        self.bob += amount
        return "paid %d" % amount

    def send(self, amount, key=None):
        if key is None:
            return 200, self.pay(amount)
        if key in self.saved:
            params, reply = self.saved[key]
            if params != amount:
                return 400, "key reused with different parameters"
            if reply is None:
                return 409, "still working"
            return 200, reply
        self.saved[key] = (amount, None)  # claim the key first: only one copy can
        reply = self.pay(amount)
        self.saved[key] = (amount, reply)
        return 200, reply


# The reply to the first try is lost, so the app sends again.
api = Api()
api.send(5)
api.send(5)
assert (api.alice, api.bob) == (10, 10)
print("nokey bob", api.bob, "alice", api.alice)

api = Api()
first = api.send(5, "k-7f3a")
again = api.send(5, "k-7f3a")
assert first == again == (200, "paid 5") and (api.alice, api.bob) == (15, 5)
print("key bob", api.bob, "alice", api.alice, "reply", again[1])

AMOUNT, OTHER, KEY, KEY2 = 5, 50, "k-7f3a", "k-91c2"
assert api.send(OTHER, KEY)[0] == 400 and api.bob == AMOUNT
print("amount", AMOUNT)
print("keys", KEY, KEY2)
print("samekey otheramount", OTHER, 400)

# The error example: Alice holds three coins and asks to send five. Nothing moves.
poor = Api()
poor.alice = 3
assert poor.send(AMOUNT)[1] == "not_enough_coins" and (poor.alice, poor.bob) == (3, 0)
print("error not_enough_coins has", poor.alice, "wants", AMOUNT)

# The trap: a new key on every try.
api = Api()
api.send(5, "k-7f3a")
api.send(5, "k-91c2")
assert api.bob == 10
print("newkey bob", api.bob)


# Two copies at once. Check first and save later: both see no key.
def check_then_act():
    api, seen = Api(), set()
    a_saw = "k" in seen
    b_saw = "k" in seen
    for saw in (a_saw, b_saw):
        if not saw:
            api.pay(5)
            seen.add("k")
    return api.bob


# Claim the key in one step before doing the work: the second copy is told to wait.
def claim_first():
    api = Api()
    codes = []

    def slow_pay(amount):
        codes.append(api.send(amount, "k")[0])  # the retry lands while the first is working
        return Api.pay(api, amount)

    api.pay = slow_pay
    codes.append(api.send(5, "k")[0])
    later = api.send(5, "k")
    assert later == (200, "paid 5")
    return api.bob, codes


assert check_then_act() == 10
bob, codes = claim_first()
assert bob == 5 and codes == [409, 200]
print("race check-then-act bob", check_then_act())
print("race claim bob", bob, "second copy", codes[0])
