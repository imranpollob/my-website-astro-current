// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// The first caller with the secret word takes 1 ether.
contract Puzzle {
    bytes32 immutable want;
    bool public solved;

    error TooLate();
    error Wrong();

    constructor(bytes32 answer_) payable {
        want = answer_;
    }

    // [card]
    function claim(string calldata word)
        external {
        if (solved) revert TooLate();
        if (keccak256(bytes(word)) != want)
            revert Wrong();
        solved = true;
        (bool ok,) = msg.sender.call{
            value: 1 ether}("");
        // [end]
        require(ok);
    }
}
