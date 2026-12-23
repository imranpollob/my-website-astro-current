"""A toy virtual memory model: one page table per process, frames handed out on first touch.

It is a teaching model, not Linux: no read-ahead, no huge pages, no shared zero page.
"""
import random

PAGE = 4096          # x86 normally supports 4K pages (kernel hugetlbpage doc)
KB, MB, GB, TB = 1024, 1024**2, 1024**3, 1024**4


class Segfault(Exception):
    pass


def split(addr):
    """A virtual address is a page number and an offset inside the page."""
    return addr // PAGE, addr % PAGE


class Machine:
    def __init__(self, frames, seed=7):
        free = list(range(frames))
        random.Random(seed).shuffle(free)
        self.free = free

    def take(self):
        return self.free.pop()


class Process:
    def __init__(self, machine, name):
        self.machine = machine
        self.name = name
        self.areas = []        # (first page, last page + 1) the process has asked for
        self.table = {}        # page number -> frame number
        self.memory = {}       # frame number -> {offset: value}
        self.faults = 0

    def map(self, first_page, pages):
        """Ask for memory: only a record is made."""
        self.areas.append((first_page, first_page + pages))

    def mapped(self, page):
        return any(a <= page < b for a, b in self.areas)

    def access(self, addr, value=None):
        """Returns (physical address, 'hit' or 'fault')."""
        page, offset = split(addr)
        event = "hit"
        if page not in self.table:
            if not self.mapped(page):
                raise Segfault(f"{self.name}: no mapping for address {addr}")
            self.table[page] = self.machine.take()
            self.memory[self.table[page]] = {}
            self.faults += 1
            event = "fault"
        frame = self.table[page]
        if value is not None:
            self.memory[frame][offset] = value
        return frame * PAGE + offset, event

    def read(self, addr):
        page, offset = split(addr)
        return self.memory[self.table[page]].get(offset, 0)

    @property
    def virtual(self):
        return sum(b - a for a, b in self.areas) * PAGE

    @property
    def resident(self):
        return len(self.table) * PAGE


class TLB:
    """A tiny cache of recent page translations, least recently used goes first."""

    def __init__(self, size=4):
        self.size, self.entries = size, []

    def look(self, page, table):
        for i, (p, frame) in enumerate(self.entries):
            if p == page:
                self.entries.append(self.entries.pop(i))
                return frame, "tlb hit"
        frame = table[page]
        self.entries.append((page, frame))
        del self.entries[: -self.size]
        return frame, "tlb miss"


def two_programs():
    """The card story: programs A and B share 8 frames and both use pages 0 to 3."""
    machine = Machine(frames=8)
    a, b = Process(machine, "A"), Process(machine, "B")
    for p in (a, b):
        p.map(0, 4)
    for page in (0, 1, 2):
        a.access(page * PAGE)
        b.access(page * PAGE)
    return a, b
