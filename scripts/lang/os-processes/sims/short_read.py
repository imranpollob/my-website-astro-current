"""A 200 byte message arrives in two pieces, so one read returns only part of it."""
from _toy import MESSAGE, Source

pieces = [b"a" * 120, b"b" * 80]
first = Source(pieces).read(MESSAGE)
assert len(first) == 120 < MESSAGE                  # not an error, just less than asked

src, buf = Source(pieces), b""
while len(buf) < MESSAGE:
    got = src.read(MESSAGE - len(buf))
    assert got                                      # zero bytes would mean the end
    buf += got
assert len(buf) == MESSAGE and src.calls == 2
print(f"asked {MESSAGE} first_read {len(first)}")
print(f"loop_reads {src.calls} total {len(buf)}")
