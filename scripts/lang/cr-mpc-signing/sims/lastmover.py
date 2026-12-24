"""TOY: why key generation commits before it reveals. A server that goes last could pick its public part."""
import hashlib
from _toy import *

lines, public, *_ = keygen()
y1, y2 = public[1][0], public[2][0]
crafted = add(mul(Z), mul(N - 1, add(y1, y2)))           # Z*G - Y1 - Y2
assert total([y1, y2, crafted]) == mul(Z)                # the "shared" key is now the last mover's own


def commit(point, salt):
    return hashlib.sha256(f"{point}|{salt}".encode()).hexdigest()


honest3 = public[3][0]
sealed = commit(honest3, "s3-salt")                      # sent before anyone reveals
assert commit(honest3, "s3-salt") == sealed
assert commit(crafted, "s3-salt") != sealed              # switching after seeing the others is caught
print("S1", y1, "S2", y2, "S3 crafted", crafted, "sum", total([y1, y2, crafted]), "= z*G for z =", Z)
print("commitment", sealed[:8])
