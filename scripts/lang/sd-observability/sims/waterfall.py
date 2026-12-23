"""One slow payment as a trace. Span times are made up."""
TRACE_ID = "7f3a"
# name, start ms, end ms, parent
SPANS = [("api: pay", 0, 2005, None),
         ("check login", 5, 10, "api: pay"),
         ("ledger query", 15, 1975, "api: pay"),
         ("save job", 1980, 1995, "api: pay")]
WAITED_MS = 1950
QUERY = next(s for s in SPANS if s[0] == "ledger query")
QUERY_MS = QUERY[2] - QUERY[1]
TOTAL_MS = SPANS[0][2]

children = [s for s in SPANS if s[3]]
assert all(0 <= a < b <= TOTAL_MS for _, a, b, _ in children)
assert all(x[2] <= y[1] for x, y in zip(children, children[1:]))          # one after another
assert max(children, key=lambda s: s[2] - s[1]) == QUERY
assert QUERY_MS == 1960 and WAITED_MS < QUERY_MS and QUERY_MS / TOTAL_MS > 0.9

if __name__ == "__main__":
    for name, a, b, parent in SPANS:
        print(f"trace {TRACE_ID} span '{name}' parent {parent}: {a} to {b} ms ({b - a} ms)")
    print(f"log line: trace {TRACE_ID}, waited {WAITED_MS} ms for a free database connection")
