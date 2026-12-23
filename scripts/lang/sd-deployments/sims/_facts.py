"""Constants the cards take from fetched sources (fetched 2026-12-22)."""

# https://sre.google/sre-book/introduction/  "roughly 70% of outages are due to changes in a live system"
OUTAGES_FROM_CHANGE_PERCENT = 70
# https://sre.google/workbook/canarying-releases/  worked example: "a canary population of 5%"
CANARY_PERCENT = 5
# https://kubernetes.io/docs/concepts/workloads/controllers/deployment/  "25% max unavailable, 25% max surge"
K8S_DEFAULT_PERCENT = 25
