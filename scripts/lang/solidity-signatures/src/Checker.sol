// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Checker {
    address public immutable signer;

    constructor(address signer_) {
        signer = signer_;
    }

    function check(bytes memory message, uint8 v, bytes32 r, bytes32 s)
        external view returns (address)
    {
        // [card]
        bytes32 h = keccak256(message);
        address who = ecrecover(h, v, r, s);
        require(who == signer, "bad sig");
        // [end]
        return who;
    }
}
