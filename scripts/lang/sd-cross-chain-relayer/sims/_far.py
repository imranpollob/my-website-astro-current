"""A toy far-chain contract: checks a committee's toy signatures, a used-id list and a rate limit.

The "signatures" are SHA-256 over a secret key and the message. They stand in for real signatures
and prove nothing outside this toy.
"""
import hashlib

from _facts import BUCKET, GUARDIANS, QUORUM, REFILL_PER_HOUR

KEYS = [f"guardian-key-{i}" for i in range(GUARDIANS)]


def body(msg):
    return "|".join(str(msg[k]) for k in ("source", "dest", "seq", "to", "amount"))


def msg_id(msg):
    """Where it came from, where it goes, and a running number."""
    return (msg["source"], msg["dest"], msg["seq"])


def sign(key, msg):
    return hashlib.sha256((key + "|" + body(msg)).encode()).hexdigest()


def attest(msg, signers):
    return {i: sign(KEYS[i], msg) for i in signers}


def proof_ok(msg, proof):
    return sum(1 for i, s in proof.items() if s == sign(KEYS[i], msg)) >= QUORUM


class Far:
    def __init__(self, bucket=None, refill=REFILL_PER_HOUR):
        self.used, self.balance, self.minted = set(), {}, 0
        self.cap, self.refill, self.left, self.at = bucket, refill, bucket, 0.0
        self.paused = False

    def deliver(self, msg, proof, hour=0.0):
        if self.paused:
            return "paused"
        if not proof_ok(msg, proof):
            return "bad proof"
        if msg_id(msg) in self.used:
            return "id already used"
        if self.cap is not None:
            self.left = min(self.cap, self.left + self.refill * (hour - self.at))
            self.at = hour
            if msg["amount"] > self.left:
                return "over the limit"
            self.left -= msg["amount"]
        self.used.add(msg_id(msg))
        self.balance[msg["to"]] = self.balance.get(msg["to"], 0) + msg["amount"]
        self.minted += msg["amount"]
        return "minted"


def lock(seq, to="Alice", amount=5):
    return dict(source="home", dest="far", seq=seq, to=to, amount=amount)
