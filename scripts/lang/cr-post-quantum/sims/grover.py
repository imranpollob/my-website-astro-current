"""Grover's search needs about the square root of the guesses (NIST PQC FAQ: quadratically fewer steps).
This is arithmetic on the step counts, not a quantum simulation."""
from math import isqrt

classical = 2 ** 256
quantum = isqrt(classical)
assert quantum == 2 ** 128 and quantum * quantum == classical
print(f"search over 2^{classical.bit_length() - 1}: about 2^{quantum.bit_length() - 1} quantum steps")
