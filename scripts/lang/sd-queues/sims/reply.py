"""The API either waits for the payout service, or saves a job and replies. Toy times, made up for the example."""
SERVICE_MS, SAVE_MS = 3000, 20              # the slow payout service, and writing one job to the queue
RATE, DOWN_S = 10, 60                       # requests a second, and how long the service is down
direct_reply = SERVICE_MS
queued_reply = SAVE_MS
failed_direct = RATE * DOWN_S               # nothing holds a request once the call fails
waiting = list(range(RATE * DOWN_S))        # queued: each one is a saved job
done = []
while waiting:                              # the service is back
    done.append(waiting.pop(0))
print(f"direct call: reply after {direct_reply} ms")
print(f"save a job: reply after {queued_reply} ms")
print(f"service down {DOWN_S} s at {RATE} a second: direct calls failed {failed_direct}")
print(f"service down {DOWN_S} s: queued jobs lost 0, finished later {len(done)}")
assert queued_reply < direct_reply and failed_direct == len(done) == 600
