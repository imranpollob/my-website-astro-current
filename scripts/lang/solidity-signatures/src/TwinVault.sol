// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Payer} from "./Payer.sol";

// Tries to stop replay by remembering signatures. A flipped signature walks past it.
contract TwinVault is Payer {
    mapping(bytes32 => bool) public used;

    constructor(address owner_) payable Payer(owner_) {}

    function claim(bytes32 note, uint256 amount, uint8 v, bytes32 r, bytes32 s) external {
        // [card]
        bytes32 id = keccak256(
            abi.encodePacked(r, s, v));
        require(!used[id], "already used");
        address who = ecrecover(note, v, r, s);
        require(who == owner, "bad sig");
        used[id] = true;
        _pay(amount);
        // [end]
    }
}
