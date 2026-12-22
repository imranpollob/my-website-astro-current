# What single steps cost, read from the trace of one real transaction.
PORT=18616 ANVIL_ARGS="--steps-tracing"
source cmd/anvil.inc
C=$(deploy src/Costs.sol:Costs)
TX=$(send $C "run()" --gas-limit 100000 | jq -r .transactionHash)
cast rpc debug_traceTransaction $TX '{}' | jq -r '.structLogs[] | select(.op=="ADD" or .op=="MSTORE" or .op=="SLOAD" or .op=="SSTORE") | "\(.op) \(.gasCost)"'
