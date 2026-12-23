"""N1 fills its table: what fails when it is full, and what keeps working."""
from _fd import DB_FILES, LIMIT, LISTEN, PEERS, STD, TooManyOpenFiles, node

t = node()
base = t.count()
assert base == STD + LISTEN + DB_FILES + PEERS == 19
clients = []
while True:
    try:
        clients.append(t.open("wallet"))
    except TooManyOpenFiles as e:
        error = str(e)
        break
assert len(clients) == LIMIT - base == 13
assert t.count() == LIMIT and error == "Too many open files"
print(f"limit {LIMIT}")
print(f"std {STD} listen {LISTEN} database {DB_FILES} peers {PEERS}")
print(f"room for wallets {len(clients)}")


def refused(kind):
    try:
        t.open(kind)
    except TooManyOpenFiles:
        return True
    return False


# Everything that needs a new number fails.
assert refused("peer") and refused("db") and refused("wallet")
print("new peer, new database file, new wallet: all refused")
# Old peers already hold their numbers, so they are still usable.
peers = [n for n, k in t.slots.items() if k == "peer"]
assert len(peers) == PEERS
print(f"old peers still open {len(peers)}")
# One wallet leaves, and the next open succeeds with the freed number.
gone = clients[0]
t.close(gone)
assert t.open("peer") == gone
print("one wallet leaves, the new peer gets its number")
