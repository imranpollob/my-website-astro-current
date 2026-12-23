"""Toy deposit service: who credits what? Alice's deposits are all five coins.

Servers may pause or die, but none of them lies.
"""
COINS = 5
SERVERS = [1, 2, 3]


def both_watch():
    """Every server watches the chain and credits what it sees."""
    balance = 0
    for _server in [1, 2]:        # two servers see the same deposit
        balance += COINS
    return balance


def split(deposits, down=None, takeover=False, only_paused=False):
    """Deposit number n belongs to server SERVERS[n % 3]. Returns credits per deposit.

    down        a server that stops answering
    takeover    another server picks up the silent server's deposits
    only_paused the silent server was only slow: it wakes and does its own deposits too
    """
    credits = {n: 0 for n in deposits}
    held = []
    for n in deposits:
        owner = SERVERS[n % 3]
        if owner != down:
            credits[n] += 1
        else:
            held.append(n)
    if takeover:
        for n in held:
            credits[n] += 1
    if only_paused:
        for n in held:
            credits[n] += 1
    return credits


deposits = list(range(1, 10))
assert both_watch() == 10

calm = split(deposits)
assert all(c == 1 for c in calm.values())

stuck = split(deposits, down=2)
waiting = sorted(n for n, c in stuck.items() if c == 0)
assert waiting == [1, 4, 7]

dead = split(deposits, down=2, takeover=True)
assert all(c == 1 for c in dead.values())

slow = split(deposits, down=2, takeover=True, only_paused=True)
twice = sorted(n for n, c in slow.items() if c == 2)
assert twice == waiting

print("coins", COINS)
print("both_watch_balance", both_watch())
print("waiting", ",".join(map(str, waiting)))
print("credited_twice_if_only_slow", ",".join(map(str, twice)))
