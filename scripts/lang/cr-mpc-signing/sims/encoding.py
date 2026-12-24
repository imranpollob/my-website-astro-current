"""The encoding flaw TSSHOCK describes: values glued with a $ sign before hashing."""
from Crypto.Hash import SHA512


def glue(values):
    return "$".join(values).encode()


def framed(values):
    """One way to give every value a clear boundary: write its length first."""
    return b"".join(len(v.encode()).to_bytes(8, "big") + v.encode() for v in values)


def h(data):
    return SHA512.new(data, truncate="256").hexdigest()[:8]


a, b = ["a$", "b"], ["a", "$b"]
assert a != b and glue(a) == glue(b) == b"a$$b" and h(glue(a)) == h(glue(b))
assert framed(a) != framed(b) and h(framed(a)) != h(framed(b))
print(a, b, "both glue to", glue(a).decode(), "hash", h(glue(a)))
print("with lengths:", h(framed(a)), h(framed(b)))
