// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Counter {
    uint256 public count;

    function add(uint256 n) external {
        count += n;
    }
}
