"""One mebibyte read in chunks of different sizes (toy costs), and the saved measurement behind the cards."""
from _toy import MIB, measured, read_in_chunks

rows = [(c, *read_in_chunks(MIB, c)) for c in (1, 100, 4096, 65536)]
for (c1, n1, t1), (c2, n2, t2) in zip(rows, rows[1:]):
    assert n2 < n1 and t2 < t1                      # bigger chunks: fewer calls, less time
for c, calls, t in rows:
    print(f"chunk {c} calls {calls} toy_time {t:.0f}")
assert rows[0][1] == MIB == 1048576 and rows[2][1] == 256

m = measured()
assert m["read_1_calls"] == rows[0][1] and m["read_4096_calls"] == rows[2][1]
assert 400_000 < m["read_1_us"] < 700_000           # "about half a second"
assert m["read_1_us"] / m["read_4096_us"] > 1000    # "less than a thousandth of that"
ratio = m["system_call_ns"] / m["function_call_ns"]
assert 80 < ratio < 150                             # "about a hundred times as long"
print(f"measured function_call_ns {m['function_call_ns']}")
print(f"measured system_call_ns {m['system_call_ns']}")
print(f"measured ratio_call {ratio:.0f}")
print(f"measured ratio_read {m['read_1_us'] / m['read_4096_us']:.0f}")
