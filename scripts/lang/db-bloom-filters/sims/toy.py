"""The 16-bit filter in the pictures: a file holding Alice, Dave and Judy."""
from _bloom import TOY_BITS, toy_add, toy_check, toy_positions

FILE = ["Alice", "Dave", "Judy"]
bits = set()
for name in FILE:
    bits = toy_add(bits, name)
    print(f"add {name:5} bits {toy_positions(name)}")
print("lit", sorted(bits), f"{len(bits)} of {TOY_BITS}")

# every added key still says maybe: no false negative
assert all(toy_check(bits, n) for n in FILE)

# Bob was never added and lands on one dark bit
dark = [p for p in toy_positions("Bob") if p not in bits]
assert dark == [10] and not toy_check(bits, "Bob")
print("Bob", toy_positions("Bob"), "dark", dark, "-> no")

# Carol was never added, yet all three bits are lit: a false positive
assert "Carol" not in FILE and toy_check(bits, "Carol")
assert not set(toy_positions("Carol")) <= set(toy_positions("Alice"))  # lit by other keys together
lit_by = {p: [n for n in FILE if p in toy_positions(n)] for p in toy_positions("Carol")}
print("Carol", toy_positions("Carol"), "lit by", lit_by, "-> maybe")

# deleting Dave by switching off Dave's bits also breaks Alice
after = bits - set(toy_positions("Dave"))
shared = set(toy_positions("Dave")) & set(toy_positions("Alice"))
assert shared == {8} and not toy_check(after, "Alice")
print("erase Dave: shared", sorted(shared), "-> Alice told no")

# one key at a time: neighbouring account numbers land on unrelated bits
spread = {n: toy_positions(f"bal_{n}") for n in ("40", "41", "42")}
for n, p in spread.items():
    print(f"key bal_{n} bits", p)
assert len({x for p in spread.values() for x in p}) == 9  # nine different bits, none shared
