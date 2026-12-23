"""Only the newest five; the sender query; write cost; a yes/no column; recent pages."""
from _table import ALICE, FLAGGED, PAGES, PER_PAGE, ROWS, SENT, Index, page_of, scan, table
from candidates import BLOCK, COVER, TO_BLOCK, rows

SELECT = ("block", "amount")

# ---- only the newest five ----
NEWEST = 5
TOP_RIGHT = TO_BLOCK.query({"to": ALICE}, SELECT, limit=NEWEST)
TOP_BLOCK = BLOCK.query({"to": ALICE}, SELECT, limit=NEWEST)

# ---- the second query: what Alice sent ----
SENT_WRONG = TO_BLOCK.query({"from": ALICE}, SELECT)
FROM_BLOCK = Index(rows, ["from", "block"])
SENT_RIGHT = FROM_BLOCK.query({"from": ALICE}, SELECT)

# ---- write cost: one new block, one entry per index per row ----
NEW_ROWS = 200                 # toy: transfers in one new block


def writes(indexes):
    return NEW_ROWS * (1 + indexes)


# ---- a column with two values ----
FLAG = Index(rows, ["flagged"])
COMMON = FLAG.query({"flagged": False}, SELECT)
RARE = FLAG.query({"flagged": True}, SELECT)

# ---- recently changed pages ----
RECENT_PAGES = 25              # toy: the newest pages, changed too recently to skip the check
RECENT = [i for i in COVER.query({"to": ALICE}, SELECT)["hits"] if page_of(i) > PAGES - RECENT_PAGES]


def check():
    assert TOP_RIGHT["entries"] == NEWEST and TOP_RIGHT["rows"] == NEWEST
    assert TOP_RIGHT["hits"] == TOP_BLOCK["hits"] and len(TOP_BLOCK["hits"]) == NEWEST
    assert TOP_RIGHT["entries"] < TOP_BLOCK["entries"] < ROWS      # it can stop, but late
    assert TOP_BLOCK["rows"] == TOP_BLOCK["entries"]               # a fetch for every entry
    assert SENT_WRONG["entries"] == ROWS and len(SENT_WRONG["hits"]) == SENT
    assert SENT_WRONG["hits"] == scan(rows, {"from": ALICE})["hits"]
    assert SENT_RIGHT["entries"] == SENT == SENT_RIGHT["rows"]
    assert [writes(n) for n in range(4)] == [200, 400, 600, 800]
    assert len(RARE["hits"]) == FLAGGED == RARE["rows"] and RARE["pages"] <= FLAGGED
    assert COMMON["rows"] == ROWS - FLAGGED and COMMON["pages"] == PAGES
    assert 0 < len(RECENT) < len(COVER.query({"to": ALICE}, SELECT)["hits"])


check()

if __name__ == "__main__":
    print(f"newest {NEWEST}: receiver-first index reads {TOP_RIGHT['entries']} entries, "
          f"block index reads {TOP_BLOCK['entries']}")
    print(f"sent by Alice: (to, block) reads {SENT_WRONG['entries']} entries and "
          f"{SENT_WRONG['rows']} rows; (from, block) reads {SENT_RIGHT['entries']}")
    print("writes for", NEW_ROWS, "new rows with 0 to 3 indexes:", [writes(n) for n in range(4)])
    print(f"flag yes: {RARE['rows']} rows on {RARE['pages']} pages; flag no: {COMMON['rows']} rows "
          f"on {COMMON['pages']} of {PAGES} pages")
    print(f"recent {RECENT_PAGES} pages hold {len(RECENT)} of Alice's rows")
