"""One balance request to N1: which steps cross into the kernel."""
memory = {}                       # what N1 already holds
disk = {"alice": 42}
steps = []


def syscall(name):
    steps.append(("system call", name))


def function(name):
    steps.append(("function", name))


def serve(user):
    syscall("read request from the network")
    function("parse request")
    if user not in memory:
        syscall("read state from disk")
        memory[user] = disk[user]
    function("build answer")
    syscall("write answer to the network")
    return memory[user]


assert serve("alice") == 42
calls = [n for kind, n in steps if kind == "system call"]
assert len(calls) == 3                               # "three trips for one question"
print(f"system_calls {len(calls)}")
print(f"balance {memory['alice']}")
for n in calls:
    print("call", n)
steps.clear()
serve("alice")
assert sum(k == "system call" for k, _ in steps) == 2   # once cached, the disk trip is skipped
print("second_time_calls 2")
