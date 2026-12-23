"""The fixed traces on the cards: the log that lies, happens-before on three servers, the clocks."""
from _causal import Event, before, concurrent, happens_before, lamport, vector

SERVERS = ["S1", "S2", "S3"]

# ---------- the puzzle: a log sorted by wall-clock time ----------
# Milliseconds past noon on a true timeline nobody can see. S2's clock runs behind.
BEHIND_MS = 300
APPROVE_TRUE, SEND_TRUE = 500, 600                   # S1 approves, then S2 sends because of it
APPROVE_STAMP, SEND_STAMP = APPROVE_TRUE, SEND_TRUE - BEHIND_MS
assert SEND_TRUE > APPROVE_TRUE and SEND_STAMP < APPROVE_STAMP
assert [k for _, k in sorted([(APPROVE_STAMP, "approved"), (SEND_STAMP, "sent")])] == ["sent", "approved"]

# ---------- happens-before: the generic picture ----------
# S1: take, tell ->  S2: hear, pass ->  S3: get. S3 also tidies on its own, early.
GENERIC = [
    Event("S3", "step", "tidy"),
    Event("S1", "step", "take"),
    Event("S1", "send", "tell"),
    Event("S2", "recv", "hear", "tell"),
    Event("S2", "send", "pass"),
    Event("S3", "recv", "get", "pass"),
]
HB = happens_before(GENERIC)
assert "tell" in HB["take"] and "hear" in HB["tell"] and "get" in HB["take"]     # the three rules
assert "tidy" not in HB["take"] and "take" not in HB["tidy"]                     # concurrent
assert "hear" not in HB["tidy"] and "tidy" not in HB["hear"]

# ---------- Lamport clocks: the withdrawal again ----------
# S1 takes Alice's request, approves it and tells S2, which sends. S3 does unrelated work.
PAY = [
    Event("S3", "step", "report"),
    Event("S1", "step", "request"),
    Event("S1", "step", "approve"),
    Event("S1", "send", "tell"),
    Event("S2", "recv", "hear", "tell"),
    Event("S2", "step", "send"),
]
L = lamport(PAY)
assert [L[x] for x in ("request", "approve", "tell", "hear", "send")] == [1, 2, 3, 4, 5]
assert L["report"] == 1
P = happens_before(PAY)
assert "send" in P["approve"] and L["approve"] < L["send"]
# the trap: a smaller number with no cause
assert L["report"] < L["send"] and "send" not in P["report"] and "report" not in P["send"]
# ties broken by server name: one line, the same for everyone
LINE = [e.label for e in sorted(PAY, key=lambda e: (L[e.label], e.server))]
assert LINE == ["request", "report", "approve", "tell", "hear", "send"]
assert all(LINE.index(a) < LINE.index(b) for a in P for b in P[a])

# ---------- vector clocks on the same run ----------
V = vector(PAY, SERVERS)
assert V["request"] == (1, 0, 0) and V["tell"] == (3, 0, 0) and V["hear"] == (3, 1, 0) and V["report"] == (0, 0, 1)
assert before(V["approve"], V["send"]) and concurrent(V["report"], V["send"])

if __name__ == "__main__":
    print(f"log stamps: approved {APPROVE_STAMP} ms, sent {SEND_STAMP} ms (true {APPROVE_TRUE}, {SEND_TRUE})")
    for e in PAY:
        print(f"{e.server} {e.label}: lamport {L[e.label]} vector {V[e.label]}")
    print("one line:", " ".join(LINE))
