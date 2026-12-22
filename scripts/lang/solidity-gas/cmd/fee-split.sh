# Where the fee goes: the sender pays used x price, the base fee part is burned.
PORT=18636 ANVIL_ARGS="--base-fee 10000000000"
source cmd/anvil.inc
C=$(deploy src/Airdrop.sol:Airdrop)
BUILDER=0x000000000000000000000000000000000000b10c
cast rpc anvil_setCoinbase $BUILDER >/dev/null
S0=$(cast balance $FROM)
R=$(send $C "drop(address[])" "[0x000000000000000000000000000000000000A11c]" --gas-price 20gwei --priority-gas-price 2gwei)
S1=$(cast balance $FROM)
USED=$(cast to-dec $(echo "$R" | jq -r .gasUsed))
PRICE=$(cast to-dec $(echo "$R" | jq -r .effectiveGasPrice))
BASE=$(cast base-fee $(cast to-dec $(echo "$R" | jq -r .blockNumber)))
TIP=$((PRICE - BASE))
PAID=$(python3 -I -c "print($S0 - $S1)")
GOT=$(cast balance $BUILDER)
[ "$TIP" = 2000000000 ] && echo "tip is 2 gwei"
[ "$PAID" = "$((USED * PRICE))" ] && echo "paid = used x (base + tip)"
[ "$GOT" = "$((USED * TIP))" ] && echo "block builder got used x tip"
[ "$((PAID - GOT))" = "$((USED * BASE))" ] && echo "burned = used x base"
