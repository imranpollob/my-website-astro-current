"""Where a write sits decides which failure loses it. Four stops between a program and the disk:
the program's own buffer, the operating system's memory, the drive's cache and the disk itself."""
STOPS = ("program buffer", "system memory", "drive cache", "disk")


def survives(stop, failure):
    """A program crash kills only the program's own memory. A power cut kills every volatile stop."""
    if failure == "program crash":
        return stop != "program buffer"
    return stop == "disk"


def write_reaches(flush, honest_drive=True):
    """Where a write sits after write(), then after an fsync."""
    if not flush:
        return "system memory"
    return "disk" if honest_drive else "drive cache"


for stop in STOPS:
    print(f"{stop}: " + ", ".join(f"{f} {'kept' if survives(stop, f) else 'lost'}" for f in ("program crash", "power cut")))

assert not survives("program buffer", "program crash")
assert survives(write_reaches(flush=False), "program crash")
assert not survives(write_reaches(flush=False), "power cut")
assert survives(write_reaches(flush=True), "power cut")
assert not survives(write_reaches(flush=True, honest_drive=False), "power cut")
print("write without fsync: survives a program crash, not a power cut")
print("fsync with a drive that lies: lost in a power cut")
