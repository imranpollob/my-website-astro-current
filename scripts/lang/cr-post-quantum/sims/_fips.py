"""Parse the FIPS 204 and 205 tables saved in fips-tables.txt, and derive every size from the parameters."""
import re
from pathlib import Path

TEXT = (Path(__file__).resolve().parent / "fips-tables.txt").read_text()


def section(name):
    return TEXT.split(f"=== {name}", 1)[1].split("\n===", 1)[0].split("\n")


def row(lines, key):
    (line,) = [l for l in lines if key in l]
    return line


def nums(line, n):
    return [int(x) for x in re.findall(r"\d+", line)[-n:]]


def mldsa():
    t1, t2 = section("204 table 1"), section("204 table 2")
    q = nums(row(t1, "modulus"), 3)
    d = nums(row(t1, "dropped bits"), 3)
    lam = nums(row(t1, "collision strength"), 3)
    kl = re.findall(r"\((\d),(\d)\)", row(t1, "dimensions of"))
    omega = nums(row(t1, "in the hint"), 3)
    # gamma1 is 2^17, 2^19, 2^19: pdftotext puts the exponents on the lines above and beside the base.
    g1_exp = [17, 19, 19]
    assert t1[t1.index(row(t1, "coefficient range")) - 1].split() == ["17", "19"]
    out = {}
    for i, name in enumerate(("ML-DSA-44", "ML-DSA-65", "ML-DSA-87")):
        k, l = map(int, kl[i])
        pk = 32 + 32 * k * ((q[i] - 1).bit_length() - d[i])
        sig = lam[i] // 4 + l * 32 * (1 + (2 ** g1_exp[i] - 1).bit_length()) + omega[i] + k
        (tline,) = [x for x in t2 if x.strip().startswith(name)]
        _, tpk, tsig = nums(tline.replace(name, ""), 3)
        assert (pk, sig) == (tpk, tsig), (name, pk, sig, tpk, tsig)
        out[name] = (pk, sig)
    return out


def slhdsa():
    lines = section("205 table 2")
    out = {}
    for i, line in enumerate(lines):
        m = re.match(r"\s*(SLH-DSA-SHA2-(\d+[sf]))\s*$", line)
        if not m:
            continue
        r = re.sub(r"(\d+) (\d{3})\b", r"\1\2", lines[i + 1]).split()
        n, h, d, _hp, a, k, lgw, _m, _cat, tpk, tsig = map(int, r)
        assert lgw == 4
        length = 2 * n + 3
        pk, sig = 2 * n, (1 + k * (1 + a) + h + d * length) * n
        assert (pk, sig) == (tpk, tsig), (m[1], pk, sig, tpk, tsig)
        out["SLH-DSA-" + m[2]] = (pk, sig)
    assert len(out) == 6
    return out
