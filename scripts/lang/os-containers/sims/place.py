"""Toy placement: a request fits a machine only if the requests already there leave room for it."""
import _quota as q

fits = [i + 1 for i, asked in enumerate(q.MACHINE_ASKED) if asked + q.REQUEST <= q.CORES]
assert fits == [3]
print("request", q.REQUEST, "fits_machines", *fits)
