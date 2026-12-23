"""Constants for the sd-queues short.

SQS_HIDE_SECONDS is from the AWS docs, "Amazon SQS visibility timeout", fetched 2026-12-22:
"The default visibility timeout for a queue is 30 seconds".
Everything else in the sims is a toy value made up for the example, and the cards say so.
"""
SQS_HIDE_SECONDS = 30      # default time a received message stays hidden
