"""A toy exchange store that can lose power at any step. A labelled toy, not a database.

Three places exist. Memory is lost on a power cut. The log on disk and the pages on disk survive.
A disk write of one page, or of one log record, is one step, and the power can fail before any step.
(A page that tears halfway is modelled apart, in torn.py.)

One deposit changes two pages: a row on the ledger page, and the customer's balance page.
"""
START = {"Alice": 10, "Bob": 5, "Carol": 7}


def fresh_disk():
    return {"balance": dict(START), "ledger": {}}


def plain_steps(deposits):
    """No log: write the ledger page, write the balance page, then say saved."""
    bal, steps = dict(START), []
    for txn, (user, amount) in enumerate(deposits, 1):
        bal[user] += amount
        steps.append(("row", txn, user, amount))
        steps.append(("bal", user, bal[user]))
        steps.append(("ack", txn))
    return steps


def wal_steps(deposits, rng):
    """Log first. The records reach the disk one by one, the commit mark last. Only then say saved.
    The pages are written later, at random times, never before their commit mark is on disk."""
    bal, steps, waiting = dict(START), [], []
    for txn, (user, amount) in enumerate(deposits, 1):
        bal[user] += amount
        steps.append(("log", ("row", txn, user, amount)))
        steps.append(("log", ("bal", txn, user, bal[user])))
        steps.append(("log", ("commit", txn)))
        steps.append(("ack", txn))
        waiting += [("row", txn, user, amount), ("bal", user, bal[user])]
        # some of the waiting pages happen to be written now; the oldest first, so a page never goes back
        for _ in range(rng.randint(0, len(waiting))):
            steps.append(waiting.pop(0))
    return steps + waiting


def rule_breaker_steps(deposits):
    """A control: one page is written before the log is on disk. The rule is broken."""
    bal, steps = dict(START), []
    for txn, (user, amount) in enumerate(deposits, 1):
        bal[user] += amount
        steps.append(("row", txn, user, amount))  # the page jumps the queue
        steps.append(("log", ("row", txn, user, amount)))
        steps.append(("log", ("bal", txn, user, bal[user])))
        steps.append(("log", ("commit", txn)))
        steps.append(("ack", txn))
        steps.append(("bal", user, bal[user]))
    return steps


def run(steps, crash_at):
    """Do the first crash_at steps, then the power fails. Returns disk, log on disk, acknowledged ids."""
    disk, log, acked = fresh_disk(), [], set()
    for step in steps[:crash_at]:
        if step[0] == "row":
            disk["ledger"][step[1]] = (step[2], step[3])
        elif step[0] == "bal":
            disk["balance"][step[1]] = step[2]
        elif step[0] == "log":
            log.append(step[1])
        else:
            acked.add(step[1])
    return disk, log, acked


def recover(disk, log):
    """Redo every change of every transaction that has its commit mark. Skip the rest.
    Writing a row by its id, or a balance by its new value, is safe to do twice."""
    done = {rec[1] for rec in log if rec[0] == "commit"}
    for rec in log:
        if rec[0] == "row" and rec[1] in done:
            disk["ledger"][rec[1]] = (rec[2], rec[3])
        elif rec[0] == "bal" and rec[1] in done:
            disk["balance"][rec[2]] = rec[3]
    return disk


def balanced(disk):
    """Every balance equals its start plus its rows in the ledger."""
    want = dict(START)
    for user, amount in disk["ledger"].values():
        want[user] += amount
    return want == disk["balance"]
