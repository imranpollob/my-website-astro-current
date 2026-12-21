"""Meeting Rooms II (LeetCode 253): every rung as its own function.

A meeting is [start, end] with start < end. Two meetings need different rooms
when they are both running at some moment. A meeting that ends at 11 and one
that starts at 11 can share a room. We return the fewest rooms that hold every
meeting. An empty list needs zero rooms.
"""
import heapq


def min_rooms_count(intervals):
    """The obvious way: at each start, count the meetings running right then."""
    best = 0
    for start, _ in intervals:
        running = 0
        for s, e in intervals:
            if s <= start < e:
                running += 1
        best = max(best, running)
    return best


def min_rooms_scan(intervals):
    """Sort by start, then give each meeting the first free room, scanning the list."""
    meetings = sorted(intervals)
    rooms = []                      # rooms[r] is when room r becomes free
    for start, end in meetings:
        for r in range(len(rooms)):
            if rooms[r] <= start:
                rooms[r] = end
                break
        else:
            rooms.append(end)
    return len(rooms)


def min_rooms(intervals):
    """Sort by start, keep the room end times in a min heap."""
    meetings = sorted(intervals)
    ends = []
    for start, end in meetings:
        if ends and ends[0] <= start:
            heapq.heappop(ends)
        heapq.heappush(ends, end)
    return len(ends)


def min_rooms_sweep(intervals):
    """Sort the starts and the ends on their own, then walk both lists."""
    starts = sorted(s for s, _ in intervals)
    ends = sorted(e for _, e in intervals)
    rooms = e = 0
    for s in starts:
        if s >= ends[e]:
            e += 1
        else:
            rooms += 1
    return rooms


def count_trace(intervals):
    """The counts of min_rooms_count, one per meeting in the given order: (start, running)."""
    out = []
    for start, _ in intervals:
        out.append((start, sum(1 for s, e in intervals if s <= start < e)))
    return out


def scan_trace(intervals):
    """The steps of min_rooms_scan: (start, end, rooms_before, scanned, room, opened, rooms_after).

    scanned is how many rooms were looked at; room is the room used (0-based).
    """
    rooms, out = [], []
    for start, end in sorted(intervals):
        before = list(rooms)
        scanned, used, opened = 0, None, False
        for r in range(len(rooms)):
            scanned += 1
            if rooms[r] <= start:
                rooms[r] = end
                used = r
                break
        else:
            rooms.append(end)
            used, opened = len(rooms) - 1, True
        out.append((start, end, before, scanned, used, opened, list(rooms)))
    return out


def heap_trace(intervals):
    """The steps of min_rooms: (start, end, heap_before, popped, heap_after), heap as a sorted list."""
    ends, out = [], []
    for start, end in sorted(intervals):
        before = sorted(ends)
        popped = None
        if ends and ends[0] <= start:
            popped = heapq.heappop(ends)
        heapq.heappush(ends, end)
        out.append((start, end, before, popped, sorted(ends)))
    return out


def sweep_trace(intervals):
    """The steps of min_rooms_sweep: (start, end_pointer_before, reused, rooms_after)."""
    starts = sorted(s for s, _ in intervals)
    ends = sorted(e for _, e in intervals)
    rooms = e = 0
    out = []
    for s in starts:
        before = e
        if s >= ends[e]:
            e += 1
            reused = True
        else:
            rooms += 1
            reused = False
        out.append((s, before, reused, rooms))
    return starts, ends, out


def min_rooms_buggy_less_than(intervals):
    """Not a rung: the heap version with < instead of <=. It calls a touch a clash."""
    meetings = sorted(intervals)
    ends = []
    for start, end in meetings:
        if ends and ends[0] < start:
            heapq.heappop(ends)
        heapq.heappush(ends, end)
    return len(ends)
