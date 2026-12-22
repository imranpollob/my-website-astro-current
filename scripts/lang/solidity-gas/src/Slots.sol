// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Slots {
    mapping(uint256 => uint256) public slot;

    function set(uint256 n, uint256 value) external {
        for (uint256 i; i < n; i++) {
            slot[i] = value;
        }
    }
}
