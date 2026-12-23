"""How far the three columns shrink in the toy, and why order matters for runs."""
from _table import (CODE, COINS, NEEDED, ROWS, WIDTHS, column_bytes, daily_volume, delta_decode,
                    delta_encode, dictionary_bytes, rle_bytes, row_scan_bytes, runs,
                    sort_by_coin_then_block, table, trim_encode, unvarints)

block, coin, amount = table()
plain_token = WIDTHS["token"] * ROWS
dict_token = dictionary_bytes() + CODE * ROWS
assert round(plain_token / dict_token) == 20

arrival_runs = len(runs(coin))
arrival_rle = dictionary_bytes() + rle_bytes(coin)
assert arrival_rle > dict_token                              # unsorted, runs make it bigger

s_block, s_coin, s_amount = sort_by_coin_then_block(block, coin, amount)
assert daily_volume(s_block, s_coin, s_amount) == daily_volume(block, coin, amount)
assert [c for c, _ in runs(s_coin)] == [0, 1, 2]
assert [n for _, n in runs(s_coin)] == [n for _, n in COINS]
sorted_rle = dictionary_bytes() + rle_bytes(s_coin)
assert sorted_rle < 100

block_bytes = delta_encode(s_block)
assert delta_decode(block_bytes) == s_block
amount_bytes = trim_encode(s_amount)
assert list(unvarints(amount_bytes)) == s_amount

total = sorted_rle + len(block_bytes) + len(amount_bytes)
plain = column_bytes(NEEDED)
_, row_bytes = row_scan_bytes()
assert 5_500_000 < total < 6_800_000
assert len(amount_bytes) > len(block_bytes) > sorted_rle     # amounts shrink least
assert 30 <= row_bytes / total < 37
K = 200_000                                                   # a sample for the card
print("sample_blocks", " ".join(str(b) for b in s_block[K:K + 4]))
print("sample_amount", s_amount[K], "bytes", len(trim_encode([s_amount[K]])))
print("sample_amount_value_bytes", (s_amount[K].bit_length() + 7) // 8)
print("token_plain", plain_token)
print("token_dictionary", dict_token)
print("token_runs_in_arrival_order", arrival_runs)
print("token_rle_in_arrival_order", arrival_rle)
print("token_rle_sorted", sorted_rle)
print("block_plain", WIDTHS["block"] * ROWS)
print("block_delta", len(block_bytes))
print("amount_plain", WIDTHS["amount"] * ROWS)
print("amount_trimmed", len(amount_bytes))
print("three_columns_plain", plain)
print("three_columns_encoded", total)
print("row_scan_over_encoded", round(row_bytes / total, 1))
