"""Adding one value per instruction, or several. A toy count of instructions."""
VALUES = (5, 2, 7, 1, 4, 3, 6, 2)
LANES = 4                                       # toy: values one instruction takes

one, single = 0, 0
for v in VALUES:
    one += v
    single += 1
many, batched = 0, 0
for i in range(0, len(VALUES), LANES):
    many += sum(VALUES[i:i + LANES])            # stands for one vector instruction
    batched += 1
assert one == many == 30
assert (single, batched) == (8, 2)
print("values", " ".join(map(str, VALUES)))
print("lanes", LANES)
print("one_at_a_time", single)
print("batched", batched)
