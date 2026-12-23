"""Three workers of different speeds pull from one queue. Toy model: seconds per job made up for the example."""
SPEED = [("fast", 1), ("middle", 2), ("slow", 4)]
JOBS, END = 20, 8
waiting = list(range(1, JOBS + 1))
print("seconds a job " + " ".join(f"{n} {s}" for n, s in SPEED))
busy = {}                                   # worker -> (job, finishes at)
done = {name: 0 for name, _ in SPEED}
for t in range(END + 1):
    for name, secs in SPEED:
        if name in busy and busy[name][1] == t:
            done[name] += 1
            print(f"t={t} {name} finished job {busy.pop(name)[0]}")
    if t == END:
        break
    for name, secs in SPEED:
        if name not in busy and waiting:
            busy[name] = (waiting.pop(0), t + secs)
            print(f"t={t} {name} takes job {busy[name][0]}")
print("done after %d s: fast %d middle %d slow %d" % (END, done["fast"], done["middle"], done["slow"]))
assert (done["fast"], done["middle"], done["slow"]) == (8, 4, 2)
