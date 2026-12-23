"""Toy signing service used by the sims. Amounts are whole hundredths of a coin."""
import bisect
import hashlib
import hmac

COIN = 100
LIMIT = 10 * COIN          # above this, a request waits for people
HOUR_CAP = 150 * COIN      # all customers together, last 60 minutes
DAY_CAP = 1500 * COIN      # all customers together, last 24 hours
NEW_ADDRESS_WAIT = 24 * 3600
APPROVERS = ("approver1", "approver2", "approver3")
NEEDED = 2
SERVICE_KEY = b"withdrawal service request key (toy)"


def digest(req):
    return hashlib.sha256("|".join(str(req[k]) for k in ("id", "customer", "amount", "address")).encode()).hexdigest()


def mac(req, key=SERVICE_KEY):
    return hmac.new(key, digest(req).encode(), hashlib.sha256).hexdigest()


def request(rid, customer, amount, address, key=SERVICE_KEY):
    req = {"id": rid, "customer": customer, "amount": amount, "address": address}
    req["mac"] = mac(req, key)
    return req


class Signer:
    def __init__(self, saved, limit=LIMIT, hour_cap=HOUR_CAP, day_cap=DAY_CAP, per_address_cap=None):
        self.saved = dict(saved)  # (customer, address) -> time it was added; the caller cannot write it
        self.limit, self.hour_cap, self.day_cap, self.per_address_cap = limit, hour_cap, day_cap, per_address_cap
        self.spent = []           # (time, address, amount) of every request said yes to
        self.times, self.cum, self.by_address = [], [0], {}
        self.seen = {}            # id -> (digest, decision)
        self.held = {}            # id -> (request, approvers so far)
        self.log = []             # only ever appended to

    def _total(self, now, window, address=None):
        """Amount said yes to in the last `window` seconds."""
        if address is not None:
            return sum(a for t, a in self.by_address.get(address, []) if now - t < window)
        return self.cum[-1] - self.cum[bisect.bisect_right(self.times, now - window)]

    def _note(self, now, rid, what):
        self.log.append((now, rid, what))

    def _sign(self, now, req):
        assert not self.times or now >= self.times[-1]
        self.spent.append((now, req["address"], req["amount"]))  # counted the moment we say yes
        self.times.append(now)
        self.cum.append(self.cum[-1] + req["amount"])
        self.by_address.setdefault(req["address"], []).append((now, req["amount"]))
        self.seen[req["id"]] = (digest(req), "signed")
        self._note(now, req["id"], "signed")
        return "signed"

    def submit(self, now, req):
        self._note(now, req["id"], "received")
        if not hmac.compare_digest(req.get("mac", ""), mac(req)):
            self._note(now, req["id"], "refused: not from the withdrawal service")
            return "refused"
        self._note(now, req["id"], "sender ok")
        if req["id"] in self.seen:
            first, decision = self.seen[req["id"]]
            self._note(now, req["id"], "repeat: " + ("same answer" if first == digest(req) else "refused, id reused"))
            return decision if first == digest(req) else "refused"
        added = self.saved.get((req["customer"], req["address"]))
        if added is None or now - added < NEW_ADDRESS_WAIT:
            decision, why = "refused", "address not on the saved list"
            self._note(now, req["id"], f"{decision}: {why}")
            self.seen[req["id"]] = (digest(req), decision)
            return decision
        self._note(now, req["id"], "address ok")
        if req["amount"] > self.limit:
            decision, why = "held", "over the limit"
        elif self.per_address_cap and self._total(now, 3600, req["address"]) + req["amount"] > self.per_address_cap:
            decision, why = "held", "address total"
        elif self.hour_cap and self._total(now, 3600) + req["amount"] > self.hour_cap:
            decision, why = "held", "hour total"
        elif self.day_cap and self._total(now, 86400) + req["amount"] > self.day_cap:
            decision, why = "held", "day total"
        else:
            return self._sign(now, req)
        self.seen[req["id"]] = (digest(req), decision)
        if decision == "held":
            self.held[req["id"]] = (req, set())
        self._note(now, req["id"], f"{decision}: {why}")
        return decision

    def approve(self, now, rid, approver, approved_digest, initiator="withdrawal service"):
        req, who = self.held[rid]
        if approver not in APPROVERS or approver == initiator:
            self._note(now, rid, f"approval refused: {approver}")
            return "held"
        if approved_digest != digest(req):
            self._note(now, rid, f"approval does not match: {approver}")
            return "held"
        who.add(approver)
        self._note(now, rid, f"approved by {approver}")
        if len(who) < NEEDED:
            return "held"
        del self.held[rid]
        return self._sign(now, req)


class RawSigner:
    """The first design: signs whatever it is given."""

    def __init__(self):
        self.signed = 0

    def sign(self, amount, address):
        self.signed += 1
        return amount
