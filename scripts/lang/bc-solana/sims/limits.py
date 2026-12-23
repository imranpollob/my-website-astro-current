"""Block limits at the time of writing (mainnet, 200 ms slots): compute units per block and per
writable account. Values: Solana docs, compute budget, "Block limits"; Agave runtime/src/slot_params.rs
(commit f48350bb93, test_cost_limits_scaling_matches_simd_0525); SIMD-0306 sets the 40 percent."""
BLOCK_CU = 50_000_000
ACCOUNT_CU = 20_000_000
assert ACCOUNT_CU * 100 == BLOCK_CU * 40
print(f"block_cu {BLOCK_CU} account_cu {ACCOUNT_CU} account_percent {ACCOUNT_CU * 100 // BLOCK_CU}")
