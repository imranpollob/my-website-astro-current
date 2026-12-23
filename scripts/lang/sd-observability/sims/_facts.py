"""Constants for the sd-observability short, each from a source fetched on 2026-12-22.

SLOT_SECONDS: ethereum.org, "Blocks": "blocks are only created and committed on Ethereum once every twelve seconds".
SLO, WINDOW_DAYS, PAGE_BURN: Google SRE workbook, "Alerting on SLOs": a 99.9% SLO over 30 days; paging at
2% of the budget in one hour, which is burn rate 14.4.
FANOUT, TAIL_SHARE: Dean and Barroso, "The Tail at Scale" (CACM 2013): 100 servers, each slow (one second)
once in a hundred requests, so 63% of user requests take more than one second.
Everything else in the sims is a made-up value for the example, and the cards say so.
"""
SLOT_SECONDS = 12
SLO = 0.999
WINDOW_DAYS = 30
PAGE_BURN = 14.4
FANOUT = 100
TAIL_SHARE = 0.01
