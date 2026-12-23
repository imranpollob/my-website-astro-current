"""New connection per call against one pooled connection."""
from _tcp import RTT_MS, SERVER_MS, TCP_TRIPS, TLS_TRIPS, call_ms, calls_ms

N = 100
new, pooled = call_ms(True), call_ms(False)
print(f"round trip {RTT_MS} ms, server work {SERVER_MS} ms")
print(f"new connection TLS 1.3: tcp {TCP_TRIPS} tls {TLS_TRIPS['1.3']} request 1 -> {new} ms")
print(f"new connection TLS 1.2: tcp {TCP_TRIPS} tls {TLS_TRIPS['1.2']} request 1 -> {call_ms(True, '1.2')} ms")
print(f"pooled call: {pooled} ms")
a, b = calls_ms(N, False), calls_ms(N, True)
print(f"{N} calls: new each time {a} ms, pooled {b} ms")

assert new == 170 and pooled == 58 and call_ms(True, "1.2") == 226
assert new - pooled == (TCP_TRIPS + TLS_TRIPS["1.3"]) * RTT_MS
assert a - b == (N - 1) * (TCP_TRIPS + TLS_TRIPS["1.3"]) * RTT_MS
assert a == 17000 and 5500 < b < 6500          # "seventeen seconds against about six"
assert new - SERVER_MS == 3 * RTT_MS           # "three round trips"
