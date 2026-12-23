"""What waiting costs: 10,000 idle threads (measured) against one epoll watch list (man page figure)."""
from _toy import CONNS, EPOLL_BYTES, measured

m = measured()
assert m["threads"] == CONNS
virtual_gb = m["virtual_added_kib"] * 1024 / 1e9
resident_mb = m["resident_added_kib"] * 1024 / 1e6
kernel_mb = m["kernel_stack_added_kib"] * 1024 / 1e6
real_mb = resident_mb + kernel_mb
watch_mb = CONNS * EPOLL_BYTES / 1e6

# the card says "about eighty gigabytes" reserved and "about a quarter of a gigabyte" really used
assert 75 <= virtual_gb <= 90
assert 200 <= real_mb <= 300
assert m["default_stack_kib"] == 8192
assert virtual_gb * 1000 > 100 * real_mb          # reserved is far more than used
assert real_mb > 50 * watch_mb                    # threads cost far more than the watch list

print(f"threads {CONNS}")
print(f"virtual_gb {virtual_gb:.0f}")
print(f"resident_mb {resident_mb:.0f}")
print(f"kernel_stack_mb {kernel_mb:.0f}")
print(f"real_mb {real_mb:.0f}")
print(f"watch_list_mb {watch_mb:.1f}")
