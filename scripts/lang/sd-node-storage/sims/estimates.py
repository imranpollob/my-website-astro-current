"""Made-up sizes for the example node."""
ACCOUNTS, ACCOUNT_BYTES = 100_000_000, 200
CHANGED_PER_BLOCK = 5_000
BLOCK_BYTES, BLOCKS_PER_SECOND = 500_000, 1
INDEX_BYTES_PER_ACCOUNT = 100
YEAR = 365 * 24 * 3600

state = ACCOUNTS * ACCOUNT_BYTES
per_block = CHANGED_PER_BLOCK * ACCOUNT_BYTES
history_year = BLOCK_BYTES * BLOCKS_PER_SECOND * YEAR
index = ACCOUNTS * INDEX_BYTES_PER_ACCOUNT
assert state == 20 * 10**9 and per_block == 10**6 and index == 10 * 10**9
assert round(history_year / 10**12) == 16 and state // per_block == 20_000
print("accounts", ACCOUNTS)
print("account_bytes", ACCOUNT_BYTES)
print("block_kb", BLOCK_BYTES // 1000)
print("blocks_per_second", BLOCKS_PER_SECOND)
print("index_bytes_per_account", INDEX_BYTES_PER_ACCOUNT)
print("state_gb", state // 10**9)
print("changed_per_block", CHANGED_PER_BLOCK)
print("new_versions_mb_per_block", per_block // 10**6)
print("history_tb_per_year", round(history_year / 10**12))
print("index_gb", index // 10**9)
print("full_copy_vs_versions", state // per_block)
