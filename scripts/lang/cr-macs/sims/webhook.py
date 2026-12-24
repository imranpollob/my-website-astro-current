"""The toy webhook: a changed time breaks the tag, a late copy is refused, a quick copy needs the event id."""
from _webhook import COPY_EARLY, COPY_LATE, EVENT, SENT_AT, TOLERANCE, Receiver, clock, sign

tag = sign(SENT_AT, EVENT)
r = Receiver()
# Moving the time forward, to make an old message look new, breaks the tag.
assert r.handle(COPY_LATE, EVENT, tag, COPY_LATE) == "bad tag"
assert r.handle(SENT_AT, EVENT, tag, SENT_AT + 1) == "ok" and r.handled == [EVENT]

# A copy inside the window passes the tag and the clock. Only the seen event id stops it.
assert COPY_EARLY - SENT_AT <= TOLERANCE
no_memory = Receiver()
assert no_memory.handle(SENT_AT, EVENT, tag, COPY_EARLY) == "ok"
assert r.handle(SENT_AT, EVENT, tag, COPY_EARLY) == "seen" and r.handled == [EVENT]

# A copy after the window is refused, even by a receiver that never saw the event.
assert COPY_LATE - SENT_AT > TOLERANCE
assert Receiver().handle(SENT_AT, EVENT, tag, COPY_LATE) == "too old"
print(f"sent {clock(SENT_AT)}, window {TOLERANCE // 60} minutes, ends {clock(SENT_AT + TOLERANCE)}")
print("changed time: bad tag")
print(f"copy at {clock(COPY_EARLY)}: passes the tag and the clock, stopped by the seen event id")
print(f"copy at {clock(COPY_LATE)}: too old")
