"""Two rules on top: a bigger order goes to the back, and pro rata shares by size."""
from _engine import Engine

eng = Engine()
eng.apply(("new", 2, "sell", 101, 2, "seller"))
eng.apply(("new", 3, "sell", 101, 1, "seller"))
assert [e[0] for e in eng.book.level["sell"][101]] == [2, 3]
eng.apply(("change", 2, 101, 5))                                   # number 2 raises its size
assert [e[0] for e in eng.book.level["sell"][101]] == [3, 2]
out = eng.apply(("new", 9, "buy", 101, 1, "Alice"))
assert out[0][1] == ("trade", 101, 1, 9, 3)
print("number 2 raises from 2 to 5 coins, number 3 has 1: the line becomes 3 then 2")

sizes, incoming = [10, 30], 8
fifo = [min(sizes[0], incoming), max(0, incoming - sizes[0])]
pro = [incoming * s // sum(sizes) for s in sizes]
assert fifo == [8, 0] and pro == [2, 6] and sum(pro) == incoming
print(f"sizes {sizes[0]} {sizes[1]} incoming {incoming}")
print(f"first in first out {fifo[0]} {fifo[1]}")
print(f"pro rata {pro[0]} {pro[1]}")
