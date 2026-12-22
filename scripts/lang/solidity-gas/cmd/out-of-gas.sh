# Three new users, but a gas limit that only reaches the third one half way.
PORT=18626 ANVIL_ARGS="--steps-tracing"
source cmd/anvil.inc
C=$(deploy src/Airdrop.sol:Airdrop)
RECEIPT=$(mktemp)
A=0x000000000000000000000000000000000000A11c
B=0x0000000000000000000000000000000000000B0b
D=0x000000000000000000000000000000000000CA11
send $C "drop(address[])" "[$A,$B,$D]" --gas-limit 75000 > "$RECEIPT" || true
jq -r '"status \(.status)"' "$RECEIPT"
jq -r 'if .gasUsed == "0x124f8" then "gas used = the whole limit" else "gas used \(.gasUsed)" end' "$RECEIPT"
TX=$(jq -r .transactionHash "$RECEIPT")
cast rpc debug_traceTransaction $TX '{}' | jq -r '[.structLogs[] | select(.op=="SSTORE")] | "writes finished: \(map(select(.error == null)) | length), ran dry on write \(length)"'
cast rpc debug_traceTransaction $TX '{}' | jq -r '"gas left at each write: \([.structLogs[] | select(.op=="SSTORE") | .gas] | join(" "))"'
echo "points: $(cast call $C 'points(address)(uint256)' $A) $(cast call $C 'points(address)(uint256)' $B) $(cast call $C 'points(address)(uint256)' $D)"
cast run $TX 2>&1 | grep -o 'EvmError: OutOfGas' | head -1
