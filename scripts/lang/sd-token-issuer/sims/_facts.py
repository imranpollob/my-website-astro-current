"""Constants from fetched primary sources (fetched 2026-12-23). The cards say "at the time of writing"."""

# https://developers.circle.com/circle-mint/howtos/transfer-on-chain
# "Delayed Withdrawals is on by default in production. When it's on, an approved address has inactive status
#  for at least 24 hours, then becomes active."
ADDRESS_DELAY_HOURS = 24

# https://developers.circle.com/cctp/concepts/finality-and-block-confirmations
# Standard Transfer from Ethereum: about 65 blocks, about 15 to 19 minutes, attested after hard finality.
CCTP_ETH_STANDARD_BLOCKS = 65
CCTP_ETH_STANDARD_MINUTES = (15, 19)
CCTP_ETH_FAST_BLOCKS = 2

# https://docs.ondo.finance/general-access-products/usdy/minting-and-redeeming
# Instant redeem limit on Ethereum per 24 hours, all users together and per user, in millions of dollars.
ONDO_ETH_REDEEM_GLOBAL_M = 15
ONDO_ETH_REDEEM_USER_M = 10
