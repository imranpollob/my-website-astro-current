// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// A vault that belongs to one owner and pays out ether.
abstract contract Payer {
    address public immutable owner;

    constructor(address owner_) payable {
        owner = owner_;
    }

    function _pay(uint256 amount) internal {
        (bool ok,) = msg.sender.call{value: amount}("");
        require(ok, "pay failed");
    }
}
