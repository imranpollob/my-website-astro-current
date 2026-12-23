"""Toy model of a process asking the kernel for bytes, shared by the sims and figures.py.

Costs are made-up units, not measurements: each system call pays a fixed toll, and each byte
copied pays a little. Only the shape matters (fewer calls, less toll).
"""
import math
import os

CALL_COST = 500          # toll for one trip into the kernel and back
BYTE_COST = 0.1          # copying one byte

MIB = 1 << 20
MESSAGES = 1000          # messages a peer sends
MESSAGE = 200            # bytes each, including a 4 byte length header
HEADER = 4
BUFFER = 64 * 1024


class Source:
    """Bytes that arrive from outside. Each read is one system call and may return less than asked."""

    def __init__(self, pieces):
        self.pieces = [bytes(p) for p in pieces]
        self.calls = 0

    def read(self, count):
        self.calls += 1
        if not self.pieces:
            return b""
        head = self.pieces[0]
        got, rest = head[:count], head[count:]
        if rest:
            self.pieces[0] = rest
        else:
            self.pieces.pop(0)
        return got


def read_in_chunks(size, chunk):
    """Read size bytes that are all waiting, chunk bytes per call. Returns (calls, toy time)."""
    src = Source([bytes(size)])
    total = 0
    while total < size:
        total += len(src.read(chunk))
    assert total == size and src.calls == math.ceil(size / chunk)
    return src.calls, src.calls * CALL_COST + size * BYTE_COST


def message(i):
    body = bytes([i % 251]) * (MESSAGE - HEADER)
    return len(body).to_bytes(HEADER, "big") + body


def one_call_each_part():
    """Header with one call, body with another: two system calls per message."""
    src = Source([b"".join(message(i) for i in range(MESSAGES))])
    out = []
    for _ in range(MESSAGES):
        n = int.from_bytes(src.read(HEADER), "big")
        out.append(src.read(n))
    return src.calls, out


def buffered():
    """Big reads into a buffer, then cut the messages apart in user space."""
    total = MESSAGES * MESSAGE
    src = Source([b"".join(message(i) for i in range(MESSAGES))])
    buf, out, got = b"", [], 0
    while got < total:
        piece = src.read(BUFFER)
        got += len(piece)
        buf += piece
        while len(buf) >= HEADER and len(buf) >= HEADER + int.from_bytes(buf[:HEADER], "big"):
            n = int.from_bytes(buf[:HEADER], "big")
            out.append(buf[HEADER:HEADER + n])
            buf = buf[HEADER + n:]
    assert not buf
    return src.calls, out


def measured():
    """The saved one-off measurement in ../measured/trips.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "measured", "trips.txt")
    with open(path) as f:
        return {k: float(v) for k, v in (l.split() for l in f if l.strip() and not l.startswith("#"))}
