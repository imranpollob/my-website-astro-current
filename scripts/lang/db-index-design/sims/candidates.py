"""The indexer's hot query, "all transfers to Alice, newest first", under each index."""
from _table import ALICE, PAGES, RECEIVED, ROWS, SENT, Index, scan, table

rows = table()
WHERE, SELECT = {"to": ALICE}, ("block", "amount")

NONE = scan(rows, WHERE)
BLOCK = Index(rows, ["block"])
BLOCK_TO = Index(rows, ["block", "to"])
TO_BLOCK = Index(rows, ["to", "block"])
COVER = Index(rows, ["to", "block"], extra=["amount"])

R = {name: ix.query(WHERE, SELECT) for name, ix in
     (("block", BLOCK), ("block_to", BLOCK_TO), ("to_block", TO_BLOCK), ("cover", COVER))}


def check():
    want = [rows[i]["block"] for i in NONE["hits"]]
    assert len(want) == RECEIVED and want == sorted(want, reverse=True)
    for r in R.values():
        assert [rows[i]["block"] for i in r["hits"]] == want      # same answer every way
    assert NONE["rows"] == ROWS and NONE["pages"] == PAGES == 250 and NONE["sort"]
    # an index on block alone: in order, but it finds nothing by receiver
    assert R["block"]["entries"] == ROWS and R["block"]["rows"] == ROWS and not R["block"]["sort"]
    # block first, receiver second: the whole list is read, only Alice's rows are fetched
    assert R["block_to"]["entries"] == ROWS and R["block_to"]["rows"] == RECEIVED
    # receiver first: only Alice's slice, already in block order
    assert R["to_block"]["entries"] == RECEIVED == R["to_block"]["rows"]
    assert not R["to_block"]["sort"]
    assert R["to_block"]["pages"] == 19                           # her rows are scattered
    assert R["cover"]["entries"] == RECEIVED and R["cover"]["rows"] == 0
    # Alice's entries sit next to each other only when the receiver leads
    at = [n for n, (k, _) in enumerate(TO_BLOCK.entries) if k[0] == ALICE]
    assert at[-1] - at[0] == RECEIVED - 1
    apart = [n for n, (k, _) in enumerate(BLOCK_TO.entries) if k[1] == ALICE]
    assert apart[-1] - apart[0] > ROWS / 2


check()

if __name__ == "__main__":
    print(f"table: {ROWS} rows on {PAGES} pages; Alice received {RECEIVED}, sent {SENT}")
    print(f"no index            entries {0:5}  rows {NONE['rows']:5}  pages {NONE['pages']:3}  sort yes")
    for name, r in R.items():
        print(f"{name:18}  entries {r['entries']:5}  rows {r['rows']:5}  pages {r['pages']:3}  "
              f"sort {'yes' if r['sort'] else 'no'}")
    print("Alice's blocks, newest first:", [rows[i]["block"] for i in NONE["hits"]][:6], "...")
