# Shared by the scripts here: start a private anvil on $PORT and stop it on exit.
anvil --port "$PORT" --silent --hardfork prague $ANVIL_ARGS &
ANVIL=$!
trap 'kill $ANVIL 2>/dev/null' EXIT
export ETH_RPC_URL="http://127.0.0.1:$PORT"
for i in $(seq 50); do cast block-number >/dev/null 2>&1 && break; sleep 0.2; done
FROM=0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266 # an unlocked anvil test account
deploy() { forge create "$1" --unlocked --from $FROM --broadcast | awk '/Deployed to:/ {print $3}'; }
send() { cast send --unlocked --from $FROM "$@" --json; }
