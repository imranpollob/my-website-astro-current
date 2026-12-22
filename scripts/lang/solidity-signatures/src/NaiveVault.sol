// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {MessageHashUtils} from "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";
import {Payer} from "./Payer.sol";

// Pays whoever brings a note signed by the owner. Do not copy: it can be replayed.
contract NaiveVault is Payer {
    using MessageHashUtils for bytes32;

    constructor(address owner_) payable Payer(owner_) {}

    // [card]
    function claim(uint256 amount, uint8 v,
        bytes32 r, bytes32 s) external {
        bytes32 h = keccak256(
            abi.encode(msg.sender, amount));
        h = h.toEthSignedMessageHash();
        address who = ecrecover(h, v, r, s);
        require(who == owner, "bad sig");
        _pay(amount);
    }
    // [end]
}
