"""The generic idea: adding twice differs from once, setting twice does not, a key makes add safe."""
from _toy import Server

print("each add is", 5, "points")

s = Server()
s.add(5)
s.add(5)  # the reply to the first was lost, so it is sent again
assert s.points == 10
print("add five, sent twice, points", s.points)

s = Server()
s.set(5)
s.set(5)
assert s.points == 5
print("set to five, sent twice, points", s.points)

s = Server()
first = s.add(5, key="k1")
again = s.add(5, key="k1")
assert s.points == 5 and first == again == 5
print("add five with one key, sent twice, points", s.points, "both replies", again)

s = Server()
s.add(5, key="k1")
s.add(5, key="k2")  # a fresh key on the retry
assert s.points == 10
print("a fresh key on the retry, points", s.points)
