"""Nagle (RFC 9293 3.7.4) meets delayed ACK (3.8.6.3). Toy: two small writes, one request."""
ACK_DELAY_MS = 200        # toy value; RFC 9293 only requires less than 500
ACK_BOUND_MS = 500        # RFC 9293: a delayed ACK must come in less than this
ONE_WAY_MS = 28


def arrive(writes, nagle):
    """When the server has the whole request. The first write always goes at once."""
    if writes == 1 or not nagle:
        return ONE_WAY_MS
    ack_back = ONE_WAY_MS + ACK_DELAY_MS + ONE_WAY_MS   # server waits, then acknowledges
    return ack_back + ONE_WAY_MS


slow, one, off = arrive(2, True), arrive(1, True), arrive(2, False)
print(f"two writes with nagle: {slow} ms, one write: {one} ms, nagle off: {off} ms")
print(f"delayed ack bound: under {ACK_BOUND_MS} ms")
assert ACK_DELAY_MS < ACK_BOUND_MS
assert one == off == ONE_WAY_MS and slow > ACK_DELAY_MS
