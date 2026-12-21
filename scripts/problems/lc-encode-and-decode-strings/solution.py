"""LeetCode 271, Encode and Decode Strings: every rung as its own pair of functions.

The task: encode(strs) turns a list of strings into ONE string, and decode(text)
turns that string back into the same list. The two functions share no state, so
decode sees only the text. Any character can appear in a string, and a string
(or the whole list) can be empty.

Rung 1  encode_plain / decode_plain   a comma after each string. Wrong when a string holds a comma.
Rung 2  encode_escape / decode_escape  a backslash marks every comma and backslash inside a string.
Rung 3  encode / decode                the length, a hash mark, then the string: nothing inside is ever read.
"""

SEP = ","
ESC = "\\"


# ---------- rung 1: a comma after each string (the shortcut that breaks) ----------
def encode_plain(strs):
    return "".join(s + SEP for s in strs)


def decode_plain(text):
    return text.split(SEP)[:-1]


# ---------- rung 2: escape the comma and the escape character ----------
def encode_escape(strs):
    parts = []
    for s in strs:
        parts.append(s.replace(ESC, ESC + ESC).replace(SEP, ESC + SEP) + SEP)
    return "".join(parts)


def decode_escape(text):
    out, cur, i = [], [], 0
    while i < len(text):
        c = text[i]
        if c == ESC:
            i += 1
            cur.append(text[i])
        elif c == SEP:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    return out


# ---------- rung 3: the length first ----------
def encode(strs):
    parts = []
    for s in strs:
        parts.append(str(len(s)) + "#" + s)
    return "".join(parts)


def decode(text):
    out, i = [], 0
    while i < len(text):
        j = text.index("#", i)
        n = int(text[i:j])
        out.append(text[j + 1:j + 1 + n])
        i = j + 1 + n
    return out


# ---------- traces the figures draw (tested in test_solution.py) ----------
def trace_encode(strs):
    """One row per string: (string, its length, the piece written)."""
    return [(s, len(s), str(len(s)) + "#" + s) for s in strs]


def trace_decode(text):
    """One row per string: (start i, position j of the hash mark, length n, the string read, next i)."""
    rows, i = [], 0
    while i < len(text):
        j = text.index("#", i)
        n = int(text[i:j])
        rows.append((i, j, n, text[j + 1:j + 1 + n], j + 1 + n))
        i = j + 1 + n
    return rows


def trace_escape_decode(text):
    """One row per character read: (index, char, action, string being built, list so far).

    action is 'add' (plain character), 'esc' (a backslash: take the next one as it is),
    'lit' (the character after a backslash, added as it is) or 'end' (a comma that ends a string).
    """
    rows, out, cur, i = [], [], [], 0
    while i < len(text):
        c = text[i]
        if c == ESC:
            rows.append((i, c, "esc", "".join(cur), list(out)))
            i += 1
            cur.append(text[i])
            rows.append((i, text[i], "lit", "".join(cur), list(out)))
        elif c == SEP:
            out.append("".join(cur))
            cur = []
            rows.append((i, c, "end", "", list(out)))
        else:
            cur.append(c)
            rows.append((i, c, "add", "".join(cur), list(out)))
        i += 1
    return rows
