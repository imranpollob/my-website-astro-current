import _facts as f

for n, ms in f.WALK_STEPS:
    print(f"{n}: {ms:g} ms")
print(f"total {f.WALK_MS:.2f} ms; ocean share {f.OCEAN_SHARE:.1f} percent; all database data in memory {f.WALK_CACHED_MS:.4f} ms")
print(f"saved by memory {f.WALK_MS - f.WALK_CACHED_MS:.4f} ms")
assert f.WALK_STEPS[0][1] == 150.0 and all(round(ms, 2) == 0.65 for _, ms in f.WALK_STEPS[1:])
assert round(f.WALK_MS, 2) == 151.95 and round(f.OCEAN_SHARE) == 99
assert round(f.WALK_MS - f.WALK_CACHED_MS, 2) == 0.45 and (f.WALK_MS - f.WALK_CACHED_MS) / f.WALK_MS < 0.005
