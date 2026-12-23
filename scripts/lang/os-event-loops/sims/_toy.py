"""Shared toy model and the saved measurement for the os-event-loops sims and figures."""
import os

CONNS = 10_000          # connections held by the toy gateway
HOOK_TALKERS = 3        # connections with something to say in one quiet moment
EPOLL_BYTES = 160       # epoll(7): roughly 160 bytes per registered descriptor on a 64-bit kernel


def measured():
    """The saved one-off measurement in ../measured/threads.txt."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "measured", "threads.txt")
    with open(path) as f:
        return {k: int(v) for k, v in (l.split() for l in f if l.strip() and not l.startswith("#"))}
