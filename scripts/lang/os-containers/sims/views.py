"""A toy of namespaces: the same processes, seen from the machine and from inside two containers."""
# host process id, program, container
PROCS = [(1, "init", None), (900, "sshd", None), (4321, "validator", "V1"), (4355, "validator", "V2")]


def view(container):
    """(pid, program) as seen from inside a container, or from the machine when container is None.
    Each container has its own process numbers, starting at 1."""
    if container is None:
        return [(pid, name) for pid, name, _ in PROCS]
    mine = [name for pid, name, c in PROCS if c == container]
    return [(i + 1, name) for i, name in enumerate(mine)]


def listen(ports, ns, port):
    """Ports are per network namespace: two namespaces can both use the same number."""
    if port in ports.setdefault(ns, set()):
        return False
    ports[ns].add(port)
    return True


host, v1, v2 = view(None), view("V1"), view("V2")
assert v1 == [(1, "validator")] and v2 == [(1, "validator")]
assert len(host) == 4 and (4321, "validator") in host
ports = {}
assert listen(ports, "V1", 9000) and listen(ports, "V2", 9000)
assert not listen(ports, "V1", 9000)
print("host", " ".join(f"{p}:{n}" for p, n in host))
print("v1", " ".join(f"{p}:{n}" for p, n in v1))
print("v2", " ".join(f"{p}:{n}" for p, n in v2))
print("port 9000 free_in_v1_and_v2 True")
