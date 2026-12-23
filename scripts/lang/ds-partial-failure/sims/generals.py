"""Gray's two generals: whatever the fixed number of messages, the last sender cannot know.

A protocol of k messages alternates between the generals. Each general acts on what reaches them.
"""


def view(general, delivered):
    """Everything one general can see: the messages sent to them that arrived."""
    return tuple(m for m in delivered if (m % 2 == 1) != (general == 1))  # odd go 1->2, even 2->1


for k in range(1, 11):
    sender = 1 if k % 2 else 2
    all_arrive = list(range(1, k + 1))
    last_lost = list(range(1, k))
    other = 3 - sender
    assert view(sender, all_arrive) == view(sender, last_lost)      # the sender sees no difference
    assert view(other, all_arrive) != view(other, last_lost)        # only the other side does
    print(f"{k} messages: general {sender} sends the last one and sees the same thing whether it arrives or not")
