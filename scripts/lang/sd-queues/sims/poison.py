"""Ten jobs, job 3 always crashes its worker. One worker. Toy model: a queue that keeps order puts a failed
job back at the front (as RabbitMQ does when it can); a queue that does not may put it at the back."""
JOBS, BAD, TRIES = 10, 3, 1000


def run(limit=None, to_front=True, horizon=TRIES):
    queue, done, dead, fails, tries = list(range(1, JOBS + 1)), [], [], 0, 0
    while queue and tries < horizon:
        job = queue.pop(0)
        tries += 1
        if job != BAD:
            done.append(job)
            continue
        fails += 1
        if limit and fails >= limit:
            dead.append(job)
        elif to_front:
            queue.insert(0, job)
        else:
            queue.append(job)
    return done, queue, dead, tries, fails


done, queue, dead, tries, fails = run()
print(f"keeps order, no limit: after {tries} tries, done {len(done)}, still waiting {len(queue)}")
assert (tries, len(done), len(queue)) == (1000, 2, 8)
print(f"jobs {JOBS}")
done, queue, dead, tries, fails = run(limit=3)
print(f"keeps order, limit 3: done {len(done)}, set aside {dead}, waiting {len(queue)}, tries {tries}")
assert (len(done), dead, queue, fails) == (9, [3], [], 3)
done, queue, dead, tries, fails = run(to_front=False)
print(f"no order, no limit: done {len(done)}, still waiting {len(queue)}, wasted tries {fails}")
assert (len(done), queue, fails) == (9, [3], 991)
