"""Made-up traffic for the example: how long does one blob take to fill?"""
from _facts import BLOB_BYTES
from _traffic import PER_SECOND, RAW_BYTES, SMALL, TPS
FILL_SECONDS = BLOB_BYTES / PER_SECOND
assert SMALL == 100 and PER_SECOND == 2000
assert BLOB_BYTES == 128 * 1024          # "about one hundred and twenty eight kilobytes"
assert 60 < FILL_SECONDS < 70            # "about a minute"

print(f"transactions per second {TPS}")
print(f"bytes raw {RAW_BYTES}")
print(f"bytes compressed {SMALL}")
print(f"bytes per second {PER_SECOND}")
print(f"blob bytes {BLOB_BYTES}")
print(f"seconds to fill one blob {FILL_SECONDS:.0f}")
