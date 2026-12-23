"""An old client reads the field "amount". Which server changes does it survive? (AIP-180's rules.)"""


def old_app(reply):
    return reply.get("amount")


first = {"amount": 5}
renamed = {"total": 5}
added = {"amount": 5, "currency": "coin"}
versions = {"v1": first, "v2": renamed}

assert old_app(first) == 5
assert old_app(renamed) is None           # renamed: the old app gets nothing
assert old_app(added) == 5                # added: still works
assert old_app(versions["v1"]) == 5       # the old app stays on version one


def show(name, reply):
    print(name, " ".join("%s=%s" % kv for kv in reply.items()), "old-app", old_app(reply))


show("first", first)
show("renamed", renamed)
show("added", added)
show("v1", versions["v1"])
show("v2", versions["v2"])
