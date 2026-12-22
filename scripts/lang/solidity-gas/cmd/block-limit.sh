# A chain with a small block gas limit: the reward loop fits, then stops fitting.
PORT=18646 ANVIL_ARGS="--gas-limit 600000"
source cmd/anvil.inc
C=$(deploy src/Club.sol:Club)
join() { for i in $(seq $1 $2); do send $C "join(address)" $(printf '0x%040x' $((i + 4096))) >/dev/null; done; }
join 1 3
echo "3 members: status $(send $C 'reward()' | jq -r .status)"
join 4 30
echo "30 members:"
cast send --unlocked --from $FROM $C "reward()" 2>&1
