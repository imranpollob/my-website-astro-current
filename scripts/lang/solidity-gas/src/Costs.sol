// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// One of each kind of step, written in assembly so the compiler keeps every one.
contract Costs {
    uint256 public stored = 7; // slot 0, already in use
    uint256 public fresh; // slot 1, still zero

    function run() external {
        assembly {
            let a := add(calldataload(0), 3)
            mstore(0, a)
            let x := sload(0) // first touch of slot 0
            pop(call(0, 0, 0, 0, 0, 0, 0)) // forget what we read
            let y := sload(0) // second touch
            sstore(0, add(y, a)) // change a used slot
            sstore(1, x) // fill an empty slot
        }
    }
}
