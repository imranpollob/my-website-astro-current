"""Lock and mint through a keeper: the two totals at every step, and what a repeated message does."""
from _link import Ledger, Link, Refused, bank_ledger


def show(step, link):
    print(f"{step:<34} locked {link.locked():>3}   copies {link.copies():>3}   "
          f"unbacked {max(0, link.copies() - link.locked()):>3}")


def run(check_ids):
    link = Link(bank_ledger(), Ledger("Ethereum copy"), check_ids)
    trail = []

    def step(label):
        trail.append((label, link.locked(), link.copies()))
        show(label, link)

    step("start")
    lock_msg = link.lock("alice", 40, "msg-1")
    step("Alice's 40 units are locked")
    link.deliver(lock_msg)
    step("40 copies are minted")
    return link, lock_msg, trail, step


print("A toy keeper that remembers message ids")
link, lock_msg, trail, step = run(check_ids=True)
burn_msg = link.burn("alice", 15, "msg-2")
step("Alice sends 15 back: burned first")
link.deliver(burn_msg)
step("then 15 units are unlocked")
# the round trip
assert [(a, b) for _, a, b in trail] == [(0, 0), (40, 0), (40, 40), (40, 25), (25, 25)]
# copies never outnumber locked units, and they are equal when nothing is in transit
assert all(copies <= locked for _, locked, copies in trail)
assert link.home.of("alice") == 75 and link.public.of("alice") == 25 and link.home.supply() == 100
try:
    link.deliver(lock_msg)
    raise SystemExit("a used message ran twice")
except Refused as e:
    print(f"lock message delivered again: refused, {e}")
assert link.copies() == 25 and link.locked() == 25

print()
print("The same keeper with no used-id check")
link, lock_msg, trail, step = run(check_ids=False)
link.deliver(lock_msg)
step("the lock message arrives again")
assert link.locked() == 40 and link.copies() == 80 and link.copies() - link.locked() == 40
