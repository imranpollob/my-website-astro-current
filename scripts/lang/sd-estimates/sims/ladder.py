import _facts as f

print("source sha256 ok")
for (n, v), (_, s) in zip(f.RUNGS, f.SCALED):
    print(f"{n}: {v:g} ns, ratio to memory {v / f.MEM:g}, memory read as one second -> {s:g} s")
print(f"SSD over datacenter round trip {f.SSD / f.DC:.3f}, ocean over SSD {f.OCEAN / f.SSD:g}, datacenter over SSD {f.DC / f.SSD:.2f}")
assert (f.L1, f.MEM, f.SSD, f.DC, f.OCEAN) == (0.5, 100.0, 150_000.0, 500_000.0, 150_000_000.0)
assert f.SSD / f.MEM == 1_500 and f.DC / f.MEM == 5_000 and f.OCEAN / f.MEM == 1_500_000
assert f.SSD / f.MEM / 60 == 25.0                                            # twenty five minutes
assert round(f.DC / f.MEM / 3600, 1) == 1.4                                  # about an hour and a half
assert round(f.OCEAN / f.MEM / 86400, 1) == 17.4                             # about seventeen days
assert f.MEM / f.L1 == 200 and round(f.DC / f.SSD, 2) == 3.33                # rungs are not all ten times apart
assert f.OCEAN / f.SSD == 1000
