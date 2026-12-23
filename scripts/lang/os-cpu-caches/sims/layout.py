"""Summing one field: full records against a packed array of that field."""
import sys
sys.dont_write_bytecode = True
from _toy import ACCOUNTS, LINE, RECORD, SLOT, Cache, account_order, walk

records = walk(account_order(), Cache(), stride=RECORD)
column = walk(account_order(), Cache(), stride=SLOT)
assert records.fetched == ACCOUNTS and column.fetched == ACCOUNTS * SLOT // LINE
assert records.fetched / column.fetched == 8
print(f"record_bytes={RECORD} record_fetches={records.fetched} column_fetches={column.fetched}")
