"""Toy capacity model: deposits arrive each second, each live server credits a fixed number a second.

A load balancer shares the work evenly. All numbers are made up for the example.
"""
PER_SERVER = 10          # deposits one server credits in a second
QUIET, RUSH, BIG = 8, 16, 24
SECONDS = 60


def run(servers, arrivals, seconds=SECONDS, dies=None):
    """dies = (second, how_many). Returns the queue length after each second."""
    queue, seen = 0, []
    for t in range(seconds):
        alive = servers - (dies[1] if dies and t >= dies[0] else 0)
        queue += arrivals
        queue -= min(queue, alive * PER_SERVER)
        seen.append(queue)
    return seen


one_quiet = run(1, QUIET)
one_rush = run(1, RUSH)
three_rush = run(3, RUSH)
three_rush_one_dies = run(3, RUSH, dies=(30, 1))
three_big = run(3, BIG)
three_big_one_dies = run(3, BIG, dies=(0, 1))

grow_one = one_rush[1] - one_rush[0]
grow_big = three_big_one_dies[1] - three_big_one_dies[0]
share3 = RUSH / 3          # each of three servers in the rush
share2 = RUSH // 2         # each of two, after one dies

assert max(one_quiet) == 0
assert 3 * PER_SERVER == 30 and 2 * PER_SERVER == 20   # the two totals the headroom card says
assert grow_one == 6 and one_rush[-1] == 360
assert max(three_rush) == 0 and max(three_rush_one_dies) == 0
assert share2 == 8 and share2 <= PER_SERVER and share3 < PER_SERVER * 2 / 3
assert max(three_big) == 0 and grow_big == 4 and three_big_one_dies[-1] == 240

print("per_server", PER_SERVER)
print("quiet", QUIET)
print("rush", RUSH)
print("big", BIG)
print("one_rush_growth", grow_one)
print("one_rush_after_minute", one_rush[-1])
print("one_rush_after_10s", one_rush[9])
print("share_of_three", f"{share3:.1f}")
print("share_of_two", share2)
print("big_two_growth", grow_big)
print("big_two_after_minute", three_big_one_dies[-1])
