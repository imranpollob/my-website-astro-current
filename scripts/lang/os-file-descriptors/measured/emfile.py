"""One-off run on one machine (not part of the checker): a real process lowers its own soft limit,
fills it on the loopback interface, and shows what a new client and an old one see.
Run: python3 -I scripts/lang/os-file-descriptors/measured/emfile.py > .../measured/emfile.out"""
import os
import platform
import resource
import socket
import subprocess
import sys

LIMIT = 32

if len(sys.argv) == 1:
    # A fresh child with only standard input, output and error open.
    sys.exit(subprocess.run([sys.executable, "-I", __file__, "child"], close_fds=True).returncode)

print(f"Linux {platform.release()}, one machine")
soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
resource.setrlimit(resource.RLIMIT_NOFILE, (LIMIT, hard))


def open_count():
    return sum(1 for n in range(LIMIT) if os.path.exists(f"/proc/self/fd/{n}"))


# The server: a listener, one old client, then files until the table is full.
srv = socket.socket()
srv.bind(("127.0.0.1", 0))
srv.listen(16)
# The clients live in another process, so they do not use this table.
helper = subprocess.Popen([sys.executable, "-I", "-c", r'''
import socket, sys
port = int(sys.argv[1])
conns = {}
for line in sys.stdin:
    cmd, name = line.split()
    if cmd == "connect":
        conns[name] = socket.create_connection(("127.0.0.1", port), 2)
        print("connected", flush=True)
    elif cmd == "ask":
        s = conns[name]
        s.sendall(b"hi")
        s.settimeout(1)
        try:
            print("reply " + s.recv(10).decode(), flush=True)
        except TimeoutError:
            print("silence", flush=True)
    elif cmd == "close":
        conns.pop(name).close()
        print("closed", flush=True)
''', str(srv.getsockname()[1])], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


def tell(cmd, name):
    helper.stdin.write(f"{cmd} {name}\n")
    helper.stdin.flush()
    return helper.stdout.readline().strip()


tell("connect", "old")
old, _ = srv.accept()
files = []
try:
    while True:
        files.append(open("/dev/null"))
except OSError as e:
    print(f"open fails: {e.strerror}; highest number {max(f.fileno() for f in files)} of limit {LIMIT}")

gone = files[0].fileno()
files[0].close()
files[0] = open("/dev/null")
print(f"closed {gone}, next open gets {files[0].fileno()}")

print("new client:", tell("connect", "new"))
try:
    srv.accept()
except OSError as e:
    print(f"accept fails: {e.strerror}")


def serve(conn):
    conn.settimeout(1)
    conn.sendall(conn.recv(10))


helper.stdin.write("ask old\n")
helper.stdin.flush()
serve(old)
print("old client:", helper.stdout.readline().strip())
print("new client:", tell("ask", "new"))

files.pop().close()
new, _ = srv.accept()
print("one number freed, accept works")

# The server closes first: the number is free at once, the connection lingers in TIME_WAIT.
port = srv.getsockname()[1]
peer_port = new.getpeername()[1]
new.settimeout(1)
new.recv(10)               # read the waiting bytes first, or close() would reset the connection
before = open_count()
new.close()
after = open_count()
tell("close", "new")


def state_lines():
    want = (f"0100007F:{port:04X}", f"0100007F:{peer_port:04X}")
    for line in open("/proc/net/tcp").read().split("\n")[1:]:
        f = line.split()
        if f and (f[1], f[2]) == want:
            yield f[3], f[9]


import time
time.sleep(0.2)
files.pop().close()          # room to open /proc/net/tcp
files.pop().close()
rows = list(state_lines())
assert rows and rows[0][0] == "06", rows
print(f"after close: open numbers {before} -> {after}; the connection is in state TIME_WAIT with inode {rows[0][1]}")
helper.stdin.close()
helper.wait()
