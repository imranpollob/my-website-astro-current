"""A secret-dependent branch: square-and-multiply style, on a toy group (integers modulo 97, addition as the step).

For each bit after the top one the loop doubles; a 1 bit adds one more step. Kocher's paper uses the same shape
for modular exponentiation. The fixed version does both steps for every bit and then picks a result with a mask.
"""
N, P = 97, 5
KEYS = (0b10000001, 0b11111111)


def branching(k):
    r, steps = P, 0
    for bit in bin(k)[3:]:
        r = 2 * r % N
        steps += 1
        if bit == "1":
            r = (r + P) % N
            steps += 1
    return r, steps


def fixed(k):
    r, steps = P, 0
    for bit in bin(k)[3:]:
        d = 2 * r % N
        a = (d + P) % N
        steps += 2
        mask = -int(bit)                  # 0 or all ones
        r = (a & mask) | (d & ~mask)
    return r, steps


for k in KEYS:
    assert branching(k)[0] == fixed(k)[0] == k * P % N
    print(f"key {k:08b}: branching loop {branching(k)[1]} steps, fixed loop {fixed(k)[1]} steps")
assert [branching(k)[1] for k in KEYS] == [8, 14]
assert [fixed(k)[1] for k in KEYS] == [14, 14]
