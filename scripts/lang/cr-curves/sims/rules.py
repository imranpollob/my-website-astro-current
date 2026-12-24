"""Toy: how many pairs of dots break the plain line rule, and how many break the one Edwards formula."""
from _toy import E_D, K_A, K_B, P, add, chord, e_add, e_points, points

pts = points(K_A, K_B)
broken, doubles, mirrors = [], 0, 0
for p in pts:
    for q in pts:
        try:
            got = chord(p, q)
            assert got == add(p, q, K_A) and got in pts
        except ValueError:  # no inverse of zero
            broken.append((p, q))
            assert p[0] == q[0]
            doubles += p == q
            mirrors += p != q
assert len(pts) == 30 and len(broken) == 60 and doubles == 30 and mirrors == 30
print(f"board K, plain line rule: {len(broken)} of {len(pts) ** 2} pairs fail ({doubles} doubles, {mirrors} mirrors)")

epts = e_points()
done = 0
for p in epts:
    for q in epts:
        r = e_add(p, q)  # would raise on a zero denominator
        assert r in epts
        done += 1
zero = (0, 1)
for p in epts:
    assert e_add(p, zero) == p  # the zero dot is an ordinary point
    mirror = (-p[0] % P, p[1])
    assert mirror in epts and e_add(p, mirror) == zero
assert done == len(epts) ** 2 and zero in epts
for p in epts[:12]:  # spot check that it behaves like a group
    for q in epts[:12]:
        for r in epts[:12]:
            assert e_add(e_add(p, q), r) == e_add(p, e_add(q, r))
print(f"Edwards toy: x^2 + y^2 = 1 + {E_D} x^2 y^2 mod {P}, {len(epts)} dots, one formula: {done} of {done} pairs, 0 fail")
