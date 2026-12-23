"""What each layer can see. Layer 4 knows an address and a port. Layer 7 has read the request line.

The route table is a toy: two pools of servers.
"""
POOLS = {"pay": ["pay-1", "pay-2"], "pics": ["pics-1", "pics-2", "pics-3"]}


def route_l7(path):
    return "pay" if path.startswith("/pay") else "pics" if path.startswith("/pics") else "pay"


def view_l4(packet):
    return (packet["dst_ip"], packet["dst_port"])


pkt_a = {"dst_ip": "203.0.113.9", "dst_port": 443, "path": "/pay/alice"}
pkt_b = {"dst_ip": "203.0.113.9", "dst_port": 443, "path": "/pics/cat.png"}
assert view_l4(pkt_a) == view_l4(pkt_b)                       # the envelope is identical
assert route_l7(pkt_a["path"]) == "pay" and route_l7(pkt_b["path"]) == "pics"
print("layer 4 sees", view_l4(pkt_a), "for both")
print("layer 7 routes /pay/alice to", route_l7(pkt_a["path"]), "and /pics/cat.png to", route_l7(pkt_b["path"]))
print("ok")
