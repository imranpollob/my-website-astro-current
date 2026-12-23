"""Two workers ask the node for the next nonce, against one counter in the database."""
from _chain import Chain, Tx


def ask_node(second_fee):
    c = Chain(5)
    a_nonce = b_nonce = c.next_nonce            # both ask before either sends
    assert c.submit(Tx(a_nonce, "alice", 30, 20, 2)) == "ok"
    answer = c.submit(Tx(b_nonce, "bob", 10, second_fee, 2 if second_fee == 20 else 3))
    c.mine(10)
    return c, a_nonce, b_nonce, answer


c, a, b, answer = ask_node(20)
assert a == b == 5 and answer == "replacement underpriced" and c.paid("bob") == 0 and c.paid("alice") == 30
print(f"same fee: both got {a}, second is {answer}, only one runs")
c, a, b, answer = ask_node(30)
assert answer == "ok" and c.paid("alice") == 0 and c.paid("bob") == 10
print(f"higher fee: both got {a}, second replaces the first, alice paid {c.paid('alice')}")


class Counter:
    """In the real design this is one row, read and moved on in one database step."""

    def __init__(self, n):
        self.next = n

    def take(self):
        n, self.next = self.next, self.next + 1
        return n


k = Counter(5)
c = Chain(5)
got = [k.take(), k.take()]
assert got == [5, 6] and k.next == 7
for n, who, amt in zip(got, ["alice", "bob"], [30, 10]):
    assert c.submit(Tx(n, who, amt, 20, 2)) == "ok"
c.mine(10)
assert c.paid("alice") == 30 and c.paid("bob") == 10
print(f"counter: handed out {got[0]} and {got[1]}, next is {k.next}, both run")
