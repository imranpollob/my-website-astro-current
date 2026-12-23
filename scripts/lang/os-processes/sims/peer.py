"""A peer sends 1,000 small messages: two reads per message, or big buffered reads."""
from _toy import BUFFER, MESSAGE, MESSAGES, buffered, message, one_call_each_part

small_calls, small = one_call_each_part()
big_calls, big = buffered()
assert small == big == [message(i)[4:] for i in range(MESSAGES)]   # same messages either way
assert small_calls == 2000 and big_calls == 4 and BUFFER == 65536
assert MESSAGES * MESSAGE == 200_000
print(f"messages {MESSAGES} bytes_each {MESSAGE}")
print(f"two_reads_per_message_calls {small_calls}")
print(f"buffered_calls {big_calls} buffer {BUFFER}")
