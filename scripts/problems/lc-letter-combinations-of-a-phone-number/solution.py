"""LeetCode 17: Letter Combinations of a Phone Number, every rung of the short.

Each function takes a string of digits from "2" to "9" and returns every string
that takes one letter from each digit's key, in key order.
"""

KEYS = {
    "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
    "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
}


def letter_combinations_loops(digits):
    """The obvious way: one loop for each key, one version for each length."""
    words = []
    if len(digits) == 1:
        for a in KEYS[digits[0]]:
            words.append(a)
    elif len(digits) == 2:
        for a in KEYS[digits[0]]:
            for b in KEYS[digits[1]]:
                words.append(a + b)
    elif len(digits) == 3:
        for a in KEYS[digits[0]]:
            for b in KEYS[digits[1]]:
                for c in KEYS[digits[2]]:
                    words.append(a + b + c)
    elif len(digits) == 4:
        for a in KEYS[digits[0]]:
            for b in KEYS[digits[1]]:
                for c in KEYS[digits[2]]:
                    for d in KEYS[digits[3]]:
                        words.append(a + b + c + d)
    return words


def letter_combinations_grow(digits):
    """Grow a list of strings, one key at a time."""
    if not digits:
        return []
    words = [""]
    for digit in digits:
        longer = []
        for word in words:
            for letter in KEYS[digit]:
                longer.append(word + letter)
        words = longer
    return words


def letter_combinations(digits):
    """Backtracking: one path that grows and shrinks, one call for each key."""
    if not digits:
        return []
    words, path = [], []

    def place(i):
        if i == len(digits):
            words.append("".join(path))
            return
        for letter in KEYS[digits[i]]:
            path.append(letter)
            place(i + 1)
            path.pop()

    place(0)
    return words


def letters_by_formula(digit):
    """The bug on the Watch out card: assumes every key has three letters."""
    first = ord("a") + 3 * (int(digit) - 2)
    return "".join(chr(first + k) for k in range(3))


def trace(digits):
    """What letter_combinations does, as (event, path) pairs, for the figures."""
    events, path = [], []

    def place(i):
        if i == len(digits):
            events.append(("found", "".join(path)))
            return
        for letter in KEYS[digits[i]]:
            path.append(letter)
            events.append(("place", "".join(path)))
            place(i + 1)
            path.pop()
            events.append(("undo", "".join(path)))

    place(0)
    return events


def grow_rounds(digits):
    """The list letter_combinations_grow holds before the first round and after each one."""
    rounds = [[""]]
    for digit in digits:
        rounds.append([word + letter for word in rounds[-1] for letter in KEYS[digit]])
    return rounds
