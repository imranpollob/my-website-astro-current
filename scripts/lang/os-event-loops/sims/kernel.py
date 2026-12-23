"""Ask the real Linux kernel to confirm what the cards say about epoll and non-blocking sockets.

Uses socket pairs, so nothing goes on the network. Linux only.
"""
import errno
import resource
import select
import socket
import tempfile

from _toy import CONNS, HOOK_TALKERS

soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
resource.setrlimit(resource.RLIMIT_NOFILE, (max(soft, min(hard, 2 * CONNS + 100)), hard))

pairs = []
ep = select.epoll()
for _ in range(CONNS):
    a, b = socket.socketpair()
    a.setblocking(False)
    ep.register(a.fileno(), select.EPOLLIN)
    pairs.append((a, b))

# a non-blocking read on a quiet connection returns at once: "nothing yet"
try:
    pairs[0][0].recv(1)
    raise AssertionError("read on a quiet socket returned data")
except BlockingIOError as e:
    assert e.errno in (errno.EAGAIN, errno.EWOULDBLOCK)

# ten thousand watched, three talk: the wait hands back exactly those three
assert ep.poll(0) == []
talkers = {pairs[i][0].fileno() for i in (11, 4242, 9001)}
for i in (11, 4242, 9001):
    pairs[i][1].send(b"x")
ready = {fd for fd, _ in ep.poll(1)}
assert ready == talkers and len(ready) == HOOK_TALKERS

# level triggered (the default) keeps telling while bytes are left; edge triggered tells once
def left_over(flags):
    a, b = socket.socketpair()
    a.setblocking(False)
    one = select.epoll()
    one.register(a.fileno(), flags)
    b.send(bytes(2048))
    assert [fd for fd, _ in one.poll(1)] == [a.fileno()]
    assert len(a.recv(1024)) == 1024
    again = [fd for fd, _ in one.poll(0.2)]
    rest = len(a.recv(4096))               # the other half is still sitting there
    try:
        a.recv(1)
        raise AssertionError("expected nothing left")
    except BlockingIOError:
        pass
    one.close(), a.close(), b.close()
    return bool(again), rest


assert left_over(select.EPOLLIN) == (True, 1024)
assert left_over(select.EPOLLIN | select.EPOLLET) == (False, 1024)

# a non-blocking write into a slow reader takes only part, then epoll says when there is room
a, b = socket.socketpair()
a.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
a.setblocking(False)
block = bytes(1 << 20)
sent = a.send(block)
assert 0 < sent < len(block)
out = select.epoll()
out.register(a.fileno(), select.EPOLLOUT)
while True:                                 # fill it completely
    try:
        a.send(block)
    except BlockingIOError:
        break
assert out.poll(0.2) == []                  # full: not writable
b.setblocking(False)
while True:                                 # the slow reader catches up
    try:
        b.recv(65536)
    except BlockingIOError:
        break
assert [fd for fd, _ in out.poll(1)] == [a.fileno()]

# regular files cannot go on the list
with tempfile.TemporaryFile() as f:
    try:
        ep.register(f.fileno(), select.EPOLLIN)
        raise AssertionError("epoll accepted a regular file")
    except PermissionError as e:
        assert e.errno == errno.EPERM

print(f"watched {CONNS} talking {len(talkers)} returned {len(ready)}")
print("quiet_nonblocking_read would_block")
print("level_triggered tells_again yes")
print("edge_triggered tells_again no left_bytes 1024")
print("full_socket_write partial_then_would_block")
print("regular_file refused EPERM")
