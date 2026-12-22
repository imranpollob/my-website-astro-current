# The measured costs behind the bars on the cards (one run).
forge test -vv 2>&1 | grep -E '^ +(steps|refund|refund-back|shop|fees|fees-fixed) '
