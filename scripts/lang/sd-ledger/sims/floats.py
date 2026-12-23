"""Money in floating point versus whole units, and how big a 64-bit whole number is in wei."""
total = 0.0
for _ in range(10):
    total += 0.1                  # one addition at a time (Python's sum() compensates, so it is not used)
cents = 0
for _ in range(10):
    cents += 10
assert total != 1.0 and repr(total) == "0.9999999999999999" and cents == 100
print(f"ten tenths {total!r} equals one {int(total == 1.0)}")
print(f"ten times ten cents {cents}")
times = 0.29 * 100
assert repr(times) == "28.999999999999996" and int(times) == 28
print(f"0.29 times 100 {times!r} cut {int(times)}")
top = 2 ** 63 - 1                 # the largest PostgreSQL bigint
wei_per_ether = 10 ** 18
assert top == 9223372036854775807 and 9 < top / wei_per_ether < 10
print(f"bigint max {top}")
print(f"bigint max in ether {top // wei_per_ether}.{top % wei_per_ether // 10 ** 16:02d}")
