"""Read, then write, on ONE account: a shared lock that is raised later can deadlock."""
from _locks import Sim, every_order


def job(read_mode):
    return [("lock", 3, read_mode), ("lock", 3, "X"), ("add", 3, -1)]


def orders(mode):
    return list(every_order(lambda: Sim({3: 100}, {"T1": job(mode), "T2": job(mode)})))


# Both take the shared lock first, then both ask to write.
s = Sim({3: 100}, {"T1": job("S"), "T2": job("S")})
s.step("T1"), s.step("T2")
assert s.locks[3] == {"T1": "S", "T2": "S"}            # both read together
s.step("T1")
assert s.wait == {"T1": ("lock", 3, "X")} and not s.cycles
s.step("T2")
assert s.cycles == [["T2", "T1"]]                      # one row, still a loop
print("shared_then_write loop on_one_row yes")
assert any(x.cycles for x in orders("S"))
for_write = orders("X")
assert not any(x.cycles for x in for_write) and all(x.bal[3] == 98 for x in for_write)
print("write_lock_at_read loops", sum(bool(x.cycles) for x in for_write))
