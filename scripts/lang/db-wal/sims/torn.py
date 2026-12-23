"""A page that tears, and a log record that is only half written. Sizes: PostgreSQL writes 8192 bytes,
disk sectors are commonly 512 bytes (PostgreSQL docs, "Reliability"). The checksum here is a toy:
zlib's CRC-32, where PostgreSQL uses CRC-32C."""
import zlib

PAGE, SECTOR = 8192, 512
SECTORS = PAGE // SECTOR
assert SECTORS == 16

old = bytes([1]) * PAGE
new = bytes([2]) * PAGE


def cut_after(k):
    return new[: k * SECTOR] + old[k * SECTOR :]


for k in range(1, SECTORS):
    torn = cut_after(k)
    assert torn != old and torn != new, "half new and half old"
    # a small change record, such as "set these bytes", does not repair the other sectors
    fixed = new[:8] + torn[8:]
    assert fixed != new
    # a full copy of the page in the log does
    image = new
    assert image == new

record = b"balance Alice 15"
stored = record + zlib.crc32(record).to_bytes(4, "big")


def valid(blob):
    return len(blob) > 4 and zlib.crc32(blob[:-4]).to_bytes(4, "big") == blob[-4:]


assert valid(stored)
for n in range(len(stored)):
    assert not valid(stored[:n]), "a half written record is thrown away"

print("page bytes", PAGE)
print("sector bytes", SECTOR)
print("sectors in a page", SECTORS)
print("cut after sectors 8: new sectors", 8, "old sectors", SECTORS - 8)
