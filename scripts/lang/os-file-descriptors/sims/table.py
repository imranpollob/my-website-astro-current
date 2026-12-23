"""Numbers are slots: the lowest free one is handed out, and closing frees it."""
from _fd import Table

t = Table()
for k in ("stdin", "stdout", "stderr"):
    t.open(k)
a = t.open("database file")
b = t.open("peer socket")
c = t.open("pipe")
assert (a, b, c) == (3, 4, 5)
print(f"database file {a}, peer socket {b}, pipe {c}")
t.close(b)
d = t.open("wallet socket")
assert d == b == 4
print(f"closed {b}, next open gets {d}")
e = t.open("database file")
assert e == 6
print(f"then {e}")
