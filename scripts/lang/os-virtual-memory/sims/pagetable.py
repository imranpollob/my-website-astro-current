"""Page tables: same addresses, different frames; isolation; translation; faults on first touch."""
from _toy import GB, PAGE, TB, TLB, Machine, Process, Segfault, split, two_programs

a, b = two_programs()
print("A table", dict(sorted(a.table.items())))
print("B table", dict(sorted(b.table.items())))
assert set(a.table) == set(b.table) == {0, 1, 2}, "both programs use the same page numbers"
assert not set(a.table.values()) & set(b.table.values()), "but never the same frame"
frames = [a.table[p] for p in (0, 1, 2)]
assert any(abs(x - y) != 1 for x, y in zip(frames, frames[1:])), "neighbouring pages sit apart"

# The same address in two programs is two places.
a.access(1000, value=5)
b.access(1000, value=9)
assert (a.read(1000), b.read(1000)) == (5, 9)
print("address 1000 holds", a.read(1000), "in A and", b.read(1000), "in B")

# The translation card: address 8200 is page 2 plus 8 bytes.
page, offset = split(8200)
assert (page, offset) == (2, 8)
phys, _ = a.access(8200)
assert phys == a.table[2] * PAGE + 8
print(f"address 8200 = page {page} + {offset}; A: frame {a.table[2]} + {offset} = {phys}")

# The TLB remembers recent translations.
tlb = TLB()
events = [tlb.look(2, a.table)[1] for _ in range(4)]
assert events == ["tlb miss", "tlb hit", "tlb hit", "tlb hit"]
print("four reads of page 2:", events)

# No mapping at all: the program is stopped. No entry reaches another program's frame.
try:
    b.access(10 * PAGE)
    raise AssertionError("expected a segfault")
except Segfault as e:
    print("segfault:", e)
assert all(b.access(p * PAGE)[0] // PAGE not in a.table.values() for p in range(4))

# The first touch faults, the second does not.
m = Machine(frames=4)
p = Process(m, "P")
p.map(0, 2)
assert p.resident == 0 and p.virtual == 2 * PAGE, "asking only records a promise"
assert [p.access(0, value=1)[1], p.access(4)[1]] == ["fault", "hit"]
print("first touch: fault, second touch: hit")

# Virtual size versus resident size, at the sizes of the measured run.
m = Machine(frames=GB // PAGE)
p = Process(m, "gig")
p.map(0, GB // PAGE)
assert (p.virtual, p.resident) == (GB, 0)
for page in __import__("random").Random(7).sample(range(GB // PAGE), 25_000):
    p.access(page * PAGE, value=1)
assert p.faults == 25_000 and p.resident == 25_000 * PAGE == 102_400_000
print("1 GB asked, 25,000 pages written: faults", p.faults, "resident", p.resident)

m = Machine(frames=20_000)
p = Process(m, "huge")
huge = 8 * TB // PAGE
assert huge == 2_147_483_648
p.map(0, huge)
for page in __import__("random").Random(7).sample(range(huge), 10_000):
    p.access(page * PAGE)
assert (p.virtual, p.resident) == (8 * TB, 40_960_000)
print("8 TB mapped, 10,000 pages read: resident", p.resident, f"({p.resident / p.virtual:.1e} of virtual)")
