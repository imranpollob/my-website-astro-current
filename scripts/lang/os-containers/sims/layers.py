"""A toy image: read only layers, one writable layer per container, copy up and delete markers."""
IMAGE = [
    {"base files": "v1"},                 # bottom layer
    {"libraries": "v1"},
    {"validator program": "v1", "config": "default"},
]
GONE = object()


class Container:
    def __init__(self, image):
        self.image, self.top = image, {}

    def read(self, name):
        if name in self.top:
            return None if self.top[name] is GONE else self.top[name]
        for layer in reversed(self.image):
            if name in layer:
                return layer[name]
        return None

    def write(self, name, value):
        self.top[name] = value            # the change lands in the writable layer

    def delete(self, name):
        self.top[name] = GONE             # a marker hides the lower file


before = [dict(layer) for layer in IMAGE]
a, b = Container(IMAGE), Container(IMAGE)
a.write("config", "mine")
assert a.read("config") == "mine" and b.read("config") == "default"
a.delete("libraries")
assert a.read("libraries") is None and b.read("libraries") == "v1"
assert IMAGE == before                    # the image never changes
a.write("signing record", "epoch 100")
a2 = Container(IMAGE)                     # a new container from the same image
assert a2.read("signing record") is None and a2.read("config") == "default"
volume = {"signing record": "epoch 100"}  # lives outside the container
assert volume["signing record"] == "epoch 100"
print("layers", len(IMAGE))
print("after_change container_a mine container_b default image_unchanged True")
print("new_container signing_record", a2.read("signing record"))
