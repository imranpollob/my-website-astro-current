"""Evaluate Reverse Polish Notation (LeetCode 150): every rung as its own function."""

OPS = ("+", "-", "*", "/")


def apply(op, a, b):
    """a op b, with division cut toward zero."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    return int(a / b)


def reduce_once(items):
    """One round of the obvious way: work out the first operator. Returns (new list, tokens read)."""
    i = 0
    while items[i] not in OPS:
        i += 1
    value = apply(items[i], int(items[i - 2]), int(items[i - 1]))
    return items[:i - 2] + [str(value)] + items[i + 1:], i + 1


def eval_reduce(tokens):
    """The obvious way: solve the first operator, shrink the list, start again from the front."""
    items = list(tokens)
    while len(items) > 1:
        items, _ = reduce_once(items)
    return int(items[0])


def reduce_rounds(tokens):
    """Every list the obvious way passes through, for the walk card."""
    rounds = [list(tokens)]
    while len(rounds[-1]) > 1:
        rounds.append(reduce_once(rounds[-1])[0])
    return rounds


def reduce_cost(tokens):
    """Tokens read while searching for the next operator, over all rounds.

    A cursor based count: it finds each first operator without copying the list, so it also runs at the size limit.
    """
    values, reads = 0, 0  # values = numbers standing before the next unread token
    for t in tokens:
        if t in OPS:
            reads += values - 2 + 3  # the values before the two operands, the two operands and the operator
            values -= 1
        else:
            values += 1
    return reads


def eval_rpn(tokens):
    stack = []
    for t in tokens:
        if t == "+":
            stack.append(stack.pop() + stack.pop())
        elif t == "*":
            stack.append(stack.pop() * stack.pop())
        elif t == "-":
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
        elif t == "/":
            b, a = stack.pop(), stack.pop()
            stack.append(int(a / b))
        else:
            stack.append(int(t))
    return stack[0]


def trace(tokens):
    """The events of eval_rpn, one per token, for the walk cards.

    A number is ("push", index, stack after, None).
    An operator is ("op", index, stack after, (a, op, b, result)).
    """
    stack, events = [], []
    for i, t in enumerate(tokens):
        if t in OPS:
            b, a = stack.pop(), stack.pop()
            r = apply(t, a, b)
            stack.append(r)
            events.append(("op", i, list(stack), (a, t, b, r)))
        else:
            stack.append(int(t))
            events.append(("push", i, list(stack), None))
    return events


# The three bugs the "Watch out" card shows.
def bug_swapped(tokens):
    """Takes the first value off the stack as the left side: wrong for minus and divide."""
    stack = []
    for t in tokens:
        if t in OPS:
            first, second = stack.pop(), stack.pop()
            stack.append(apply(t, first, second))
        else:
            stack.append(int(t))
    return stack[0]


def bug_floor(tokens):
    """Uses // for divide: rounds down, not toward zero."""
    stack = []
    for t in tokens:
        if t in OPS:
            b, a = stack.pop(), stack.pop()
            stack.append(a // b if t == "/" else apply(t, a, b))
        else:
            stack.append(int(t))
    return stack[0]


def bug_isdigit(tokens):
    """Spots numbers with isdigit(): a negative number is taken for an operator."""
    stack = []
    for t in tokens:
        if t.isdigit():
            stack.append(int(t))
        else:
            b, a = stack.pop(), stack.pop()
            stack.append(apply(t, a, b))
    return stack[0]
