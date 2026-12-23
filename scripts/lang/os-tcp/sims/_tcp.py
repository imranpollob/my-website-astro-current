"""Toy models of a TCP connection for the os-tcp short. No loss unless a sim says so.

Real-world inputs, each from a source on the short:
  RTT_MS      56, High Performance Browser Networking's New York to London figure over fibre
  IW          10 segments, RFC 6928 and TCP_INIT_CWND in Linux include/net/tcp.h
  MSS         1460 bytes, RFC 6928 (10 segments are at most 14600 bytes)
  TLS trips   TLS 1.3 full handshake 1 round trip, TLS 1.2 full handshake 2 (HPBN, TLS chapter)
The server work time and the block size are made-up examples."""
import math

RTT_MS = 56
IW = 10
MSS = 1460
SERVER_MS = 2                 # example
BLOCK_BYTES = 200_000         # example: a block with all its transactions
TCP_TRIPS = 1
TLS_TRIPS = {"1.3": 1, "1.2": 2}


def call_ms(new, tls="1.3", rtt=RTT_MS, server=SERVER_MS):
    """One small call. new: dial TCP and TLS first. The reply fits in the first window."""
    trips = (TCP_TRIPS + TLS_TRIPS[tls] if new else 0) + 1
    return trips * rtt + server


def calls_ms(n, pooled, tls="1.3"):
    """n calls one after another. Pooled: only the first dials."""
    if pooled:
        return call_ms(True, tls) + (n - 1) * call_ms(False, tls)
    return n * call_ms(True, tls)


def segments(size, mss=MSS):
    return math.ceil(size / mss)


def rounds(size, window=IW):
    """Slow start with no loss and one ACK per segment: the window doubles each round trip.
    Returns the segments sent in each round trip."""
    left, out = segments(size), []
    while left:
        send = min(window, left)
        out.append(send)
        left -= send
        window *= 2
    return out


def in_order(arrivals):
    """arrivals: [(time, seq)]. TCP hands seq n to the program only after every seq before it.
    Returns seq -> time the program can read it."""
    got = dict((seq, t) for t, seq in arrivals)
    out, ready = {}, 0
    for seq in sorted(got):
        ready = max(ready, got[seq])
        out[seq] = ready
    return out
