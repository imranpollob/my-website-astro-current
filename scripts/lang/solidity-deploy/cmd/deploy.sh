# A real deploy on a local anvil chain: a transaction with no recipient, sent from an unlocked account.
url=http://127.0.0.1:8649
anvil --port 8649 --silent >/dev/null 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null' EXIT
for i in $(seq 50); do cast chain-id --rpc-url $url >/dev/null 2>&1 && break; sleep 0.1; done

alice=0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
code=$(forge inspect Shop bytecode)
next=$(cast compute-address $alice --rpc-url $url); next=${next##* }
echo "predicted: $next"
hash=$(cast send --rpc-url $url --unlocked --from $alice --create $code "constructor(uint256)" 100 --json | grep -o '"transactionHash":"0x[0-9a-f]*"' | head -1 | cut -d'"' -f4)
cast receipt --rpc-url $url $hash --json | grep -o '"to":[^,}]*'
echo "contractAddress: $(cast receipt --rpc-url $url $hash contractAddress)"
input=$(cast tx --rpc-url $url $hash input)
echo "data starts: ${input:0:18}"
echo "data bytes: $(( (${#input} - 2) / 2 ))"
echo "stored bytes: $(cast codesize --rpc-url $url $next)"
echo "owner: $(cast call --rpc-url $url $next 'owner()(address)')"
echo "total: $(cast call --rpc-url $url $next 'total()(uint256)')"
after=$(cast compute-address $alice --rpc-url $url); echo "predicted next: ${after##* }"
