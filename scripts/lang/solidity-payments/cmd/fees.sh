# a block's fees reach a contract that has no receive function
PORT=18611
RPC=http://127.0.0.1:$PORT
anvil --port $PORT --silent &
PID=$!
trap 'kill $PID' EXIT
for i in $(seq 50); do cast block-number --rpc-url $RPC >/dev/null 2>&1 && break; sleep 0.2; done
FROM=$(cast rpc eth_accounts --rpc-url $RPC | cut -d'"' -f2)
send() { cast send --rpc-url $RPC --unlocked --from $FROM "$@"; }
JAR=$(send --json --create $(forge inspect StrictJar bytecode) | sed 's/.*"contractAddress":"\(0x[0-9a-fA-F]*\)".*/\1/')
send $JAR --value 1ether >/dev/null 2>&1 || echo "plain send to the jar: rejected"
echo "jar balance before: $(cast balance $JAR --rpc-url $RPC)"
cast rpc anvil_setCoinbase $JAR --rpc-url $RPC >/dev/null
send 0x000000000000000000000000000000000000dEaD --value 1 --priority-gas-price 2gwei >/dev/null
[ "$(cast balance $JAR --rpc-url $RPC)" != 0 ] && echo "jar balance after one block: above zero"
