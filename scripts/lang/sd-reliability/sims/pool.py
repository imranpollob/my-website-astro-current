"""Thread exhaustion, a time limit, and bulkheads, in the toy model of _pool.py."""
import _pool

PER_KIND = _pool.RUN_S * _pool.TICK_HZ

nolimit = _pool.run()
assert nolimit["all_stuck_at"] == 3.0                       # "stuck within three seconds"
# once every worker is stuck, nothing at all gets done
assert nolimit["done"]["history"] <= nolimit["done"]["balance"] <= 3 * _pool.TICK_HZ
print(f"no limit: all {_pool.WORKERS} stuck after {nolimit['all_stuck_at']:g} s, "
      f"balance ok {nolimit['done']['balance']} of {PER_KIND}")

limit = _pool.run(limit_s=1)
assert limit["held_max"] == 10 and limit["all_stuck_at"] is None
assert limit["failed"]["balance"] == limit["failed"]["history"] == 0
print(f"limit 1 s: price holds at most {limit['held_max']}, "
      f"balance ok {limit['done']['balance']} of {PER_KIND}")

bulk = _pool.run(pools=dict.fromkeys(_pool.KINDS, 10))
assert bulk["held_max"] == 10
assert bulk["failed"] == {"price": PER_KIND, "balance": 0, "history": 0}
print(f"bulkheads: price holds at most {bulk['held_max']}, price ok {bulk['done']['price']}, "
      f"balance ok {bulk['done']['balance']}, history ok {bulk['done']['history']} of {PER_KIND}")
