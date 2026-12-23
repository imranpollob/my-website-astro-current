"""Real-world constants on the cards. Fetched, not measured and not from memory."""

# RocksDB wiki, "MemTable": write_buffer_size, the size of a single memtable, default 64MB.
# https://github.com/meta/rocksdb/wiki/MemTable (fetched 2026-12-23)
ROCKSDB_MEMTABLE_BYTES = 64 * 1024 * 1024
print("rocksdb default memtable MB", ROCKSDB_MEMTABLE_BYTES // (1024 * 1024))
