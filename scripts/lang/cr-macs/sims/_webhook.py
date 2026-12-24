"""A toy webhook receiver: the time is inside the tagged data. Not Stripe's exact format.

TOLERANCE is the five-minute default that Stripe's libraries use, from https://docs.stripe.com/webhooks
at the time of writing. The message layout and the event id rule below are our toy's own.
"""
import hashlib
import hmac

from _exchange import SECRET

TOLERANCE = 5 * 60                      # seconds
SENT_AT = 12 * 3600                     # 12:00, as seconds into the day
EVENT = "event 7"
COPY_EARLY, COPY_LATE = SENT_AT + 150, SENT_AT + 8 * 60      # when the two copies arrive


def sign(sent_at: int, event: str) -> bytes:
    return hmac.new(SECRET, f"{sent_at}.{event}".encode(), hashlib.sha256).digest()


def clock(seconds: int) -> str:
    return f"{seconds // 3600:02d}:{seconds % 3600 // 60:02d}"


class Receiver:
    def __init__(self):
        self.seen = set()
        self.handled = []

    def handle(self, sent_at: int, event: str, tag: bytes, now: int) -> str:
        if not hmac.compare_digest(sign(sent_at, event), tag):
            return "bad tag"
        if now - sent_at > TOLERANCE:
            return "too old"
        if event in self.seen:
            return "seen"
        self.seen.add(event)
        self.handled.append(event)
        return "ok"
