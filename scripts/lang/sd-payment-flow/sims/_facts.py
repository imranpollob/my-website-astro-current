"""Constants from primary sources, fetched 2026-12-23. Not simulated."""

# https://docs.stripe.com/payments/place-a-hold-on-a-payment-method
ONLINE_HOLD_DAYS = 7        # "The amount is typically on hold for 7 days for online payments"
CAPTURES_PER_HOLD = 1       # "you can only perform one capture on an authorized payment for most payments"
# https://docs.stripe.com/webhooks
WEBHOOK_OK_STATUS = 200     # "you must return a 200 response before updating a customer's invoice"
WEBHOOK_RETRY_DAYS = 3      # "up to three days with an exponential back off in live mode"
# https://docs.stripe.com/disputes/how-disputes-work
DISPUTE_DAYS = 120          # "Usually within 120 days of payment"
# https://docs.stripe.com/payments/stablecoin-payments
STABLECOIN_MANUAL_CAPTURE = False
STABLECOIN_DISPUTES = False
