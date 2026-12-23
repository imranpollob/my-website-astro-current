"""Where a 16 GB node host's memory goes, and who gives way when a program asks for more. Toy sizes, in GB tenths."""

TOTAL = 160          # 16.0 GB, counted in tenths of a GB
PROGRAMS = 40        # 4.0 GB: the node and everything else
RESERVE = 8          # 0.8 GB the toy kernel keeps free

programs, cache = PROGRAMS, 8
states = []
for read in (0, 20, 40, 40):      # the node keeps reading new parts of its files
    cache += min(read, TOTAL - programs - cache - RESERVE)
    states.append((programs, cache, TOTAL - programs - cache))
cache += TOTAL - programs - cache - RESERVE
states.append((programs, cache, TOTAL - programs - cache))
for p, c, f in states:
    assert p + c + f == TOTAL and f >= RESERVE
free = TOTAL - programs - cache
assert free == RESERVE
not_free_pct = round(100 * (TOTAL - free) / TOTAL)
assert not_free_pct == 95
# toy estimate of "available": free memory plus cache that can be dropped (the toy's cache is all clean)
available = free + cache
assert cache > programs * 2 and available == TOTAL - programs


def g(x):
    return f"{x / 10:.1f}"


print(f"total_gb {g(TOTAL)}")
for p, c, f in states:
    print(f"state programs {g(p)} cache {g(c)} free {g(f)}")
print(f"not_free_percent {not_free_pct}")
print(f"available_gb {g(available)}")

# a program asks for 3 GB while free is down to the reserve: clean cache pages are dropped to make room
ASK = 30
programs2, cache2, free2 = programs + ASK, cache - ASK, free
assert cache2 > 0 and programs2 + cache2 + free2 == TOTAL and free2 == RESERVE
print(f"ask_gb {g(ASK)}")
print(f"after programs {g(programs2)} cache {g(cache2)} free {g(free2)}")
