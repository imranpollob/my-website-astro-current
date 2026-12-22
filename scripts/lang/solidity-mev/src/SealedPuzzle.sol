// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// Commit first, reveal after the commit window has closed.
contract SealedPuzzle {
    bytes32 immutable answer;
    uint256 public immutable openAt;
    mapping(address => bytes32) public seals;
    address public winner;

    error Closed();
    error TooEarly();
    error Wrong();

    constructor(bytes32 answer_, uint256 openAt_) {
        answer = answer_;
        openAt = openAt_;
    }

    function commit(bytes32 seal) external {
        if (block.timestamp >= openAt) revert Closed();
        // [commit]
        seals[msg.sender] = seal;
        // [end]
    }

    function reveal(string calldata word, bytes32 salt) external {
        if (block.timestamp < openAt) revert TooEarly();
        if (winner != address(0)) revert Closed();
        // [reveal]
        bytes32 check = keccak256(
            abi.encode(msg.sender, word, salt));
        if (check != seals[msg.sender])
            revert Wrong();
        // [end]
        if (keccak256(bytes(word)) != answer) revert Wrong();
        winner = msg.sender;
    }
}
