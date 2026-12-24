"""Fields glued together with no separators: two different requests, one and the same HMAC tag."""
from _exchange import glued, separated, short_tag as tag


assert glued(12, 3) == glued(1, 23) == b"123"
assert tag(glued(12, 3)) == tag(glued(1, 23))
assert tag(separated(12, 3)) != tag(separated(1, 23))
print(f"account 12, amount 3  -> signed bytes {glued(12, 3).decode()}  tag {tag(glued(12, 3))}")
print(f"account 1,  amount 23 -> signed bytes {glued(1, 23).decode()}  tag {tag(glued(1, 23))}")
print(f"with separators       -> {tag(separated(12, 3))} and {tag(separated(1, 23))}")
