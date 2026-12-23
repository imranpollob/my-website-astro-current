"""Two published timings, compared.

Peter Norvig's approximate timings for a typical PC (norvig.com/21-days.html):
  fetch from main memory            100 nanoseconds
  send packet US to Europe and back 150 milliseconds
Rotem-Gal-Oz, Fallacies of Distributed Computing Explained, quoting Ingo Rammer:
  at the speed of light a Europe to US ping and back takes at least 30 milliseconds.
"""
MEMORY_NS = 100
OCEAN_MS = 150
FLOOR_MS = 30

ratio = OCEAN_MS * 1_000_000 // MEMORY_NS
days = ratio / 86_400          # if one memory read took one second

assert ratio == 1_500_000
assert int(days) == 17
assert FLOOR_MS < OCEAN_MS

print("memory_ns", MEMORY_NS)
print("ocean_ms", OCEAN_MS)
print("floor_ms", FLOOR_MS)
print("ratio", ratio)
print("days_if_memory_were_one_second", int(days))
