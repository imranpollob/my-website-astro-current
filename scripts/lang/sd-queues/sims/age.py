"""Two queues: which one is in trouble? Toy numbers."""
busy_waiting, busy_rate = 2000, 10000       # jobs waiting, jobs finished a second
busy_oldest = busy_waiting / busy_rate
stuck_every_s, stopped_s = 60, 30 * 60      # one job a minute, workers stopped half an hour ago
arrivals = list(range(0, stopped_s, stuck_every_s))
stuck_waiting, stuck_oldest = len(arrivals), stopped_s - arrivals[0]
print(f"busy queue: {busy_waiting} waiting, {busy_rate} done a second, oldest {busy_oldest} s")
print(f"stuck queue: {stuck_waiting} waiting, workers stopped, oldest {stuck_oldest // 60} min")
assert busy_oldest == 0.2 and stuck_waiting == 30 and stuck_oldest == 1800
