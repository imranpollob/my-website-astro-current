"""A shared 16 GB machine: the process that grew is not the one that dies."""
from _mem import pick

TOTAL = 16.0
n1, other = 11.0, 1.0
shipper = 1.0
while n1 + other + shipper < TOTAL:          # grow until the machine is full
    shipper += 0.5
print(f"at_kill n1 {n1} shipper {shipper} other {other}")
procs = {"n1": (n1, 0), "shipper": (shipper, 0), "other": (other, 0)}
victim = pick(procs, TOTAL)
print(f"victim {victim}")
assert shipper == 4.0 and victim == "n1" and n1 > 2 * shipper

procs["n1"] = (n1, -500)
print(f"victim_with_n1_adjusted {pick(procs, TOTAL)}")
assert pick(procs, TOTAL) == "shipper"
